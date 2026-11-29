"""Lectura y edición transaccional del contenido por claves estables (T-24, ADR-001)."""

from collections import defaultdict
from uuid import UUID

from sqlalchemy import Connection, text

from nukyro.engine.model import DomainError
from nukyro.engine.validation import validate
from nukyro.modules.publishing import importer, queries


def _rows(conn: Connection, sql: str, version: UUID) -> list[dict]:
    return [dict(row) for row in conn.execute(text(sql), {"v": version}).mappings()]


def _group(rows: list[dict], by: str) -> dict:
    groups = defaultdict(list)
    for row in rows:
        groups[row.pop(by)].append(row)
    return groups


def _nodes(conn: Connection, version: UUID) -> list[dict]:
    nodes = _rows(
        conn,
        "SELECT n.key, n.node_type AS type, n.title, n.body, n.project_phase AS phase, "
        "next.key AS next FROM nukyro.nodes n "
        "LEFT JOIN nukyro.nodes next ON next.id = n.default_next_node_id "
        "WHERE n.version_id = :v ORDER BY n.position, n.key",
        version,
    )
    decisions = _rows(
        conn,
        "SELECT n.key AS node, p.requires_justification, p.evaluated_for_h05 AS h05, "
        "p.min_correct_reasons AS min_correct, o.key AS objective, p.affected_parties "
        "FROM nukyro.decision_points p JOIN nukyro.nodes n ON n.id = p.node_id "
        "JOIN nukyro.learning_objectives o ON o.id = p.learning_objective_id "
        "WHERE p.version_id = :v",
        version,
    )
    options = _group(
        _rows(
            conn,
            "SELECT n.key AS node, o.key, o.label, o.description, o.effects, next.key AS next "
            "FROM nukyro.options o JOIN nukyro.nodes n ON n.id = o.node_id "
            "LEFT JOIN nukyro.nodes next ON next.id = o.next_node_id "
            "WHERE o.version_id = :v ORDER BY o.position, o.key",
            version,
        ),
        "node",
    )
    reasons = _group(
        _rows(
            conn,
            "SELECT n.key AS node, r.key, r.label, r.is_correct AS correct "
            "FROM nukyro.justification_reasons r JOIN nukyro.nodes n ON n.id = r.node_id "
            "WHERE r.version_id = :v ORDER BY r.position, r.key",
            version,
        ),
        "node",
    )
    references = _group(
        _rows(
            conn,
            "SELECT n.key AS node, r.key FROM nukyro.decision_references d "
            "JOIN nukyro.nodes n ON n.id = d.node_id "
            "JOIN nukyro.educational_references r ON r.id = d.reference_id "
            "WHERE d.version_id = :v ORDER BY r.key",
            version,
        ),
        "node",
    )
    feedback = _group(
        _rows(
            conn,
            "SELECT n.key AS node, f.category, f.body, o.key AS option "
            "FROM nukyro.feedback_items f JOIN nukyro.nodes n ON n.id = f.node_id "
            "LEFT JOIN nukyro.options o ON o.id = f.option_id "
            "WHERE f.version_id = :v ORDER BY f.position, f.category, f.body, o.key",
            version,
        ),
        "node",
    )
    by_key = {node["key"]: node for node in nodes}
    for key, node in by_key.items():
        node["feedback"] = feedback.get(key, [])
    for decision in decisions:
        key = decision.pop("node")
        by_key[key].update(
            decision,
            options=options.get(key, []),
            reasons=reasons.get(key, []),
            references=[row["key"] for row in references.get(key, [])],
        )
    return nodes


def _question_sets(conn: Connection, version: UUID) -> tuple[dict, dict]:
    sets = _rows(
        conn,
        "SELECT set_type, requires_all_answers FROM nukyro.question_sets "
        "WHERE version_id = :v ORDER BY set_type",
        version,
    )
    questions = _rows(
        conn,
        "SELECT q.id, s.set_type, q.key, q.prompt, q.topic, o.key AS objective, "
        "a.key AS assesses, r.key AS requires FROM nukyro.questions q "
        "JOIN nukyro.question_sets s ON s.id = q.question_set_id "
        "JOIN nukyro.learning_objectives o ON o.id = q.learning_objective_id "
        "LEFT JOIN nukyro.nodes a ON a.id = q.assesses_decision_node_id "
        "LEFT JOIN nukyro.nodes r ON r.id = q.requires_node_id "
        "WHERE q.version_id = :v ORDER BY q.position, q.key",
        version,
    )
    options = _group(
        _rows(
            conn,
            "SELECT question_id, key, label, is_correct AS correct FROM nukyro.question_options "
            "WHERE version_id = :v ORDER BY position, key",
            version,
        ),
        "question_id",
    )
    for question in questions:
        question["options"] = options.get(question.pop("id"), [])
    by_type = _group(questions, "set_type")
    return (
        {row["set_type"]: by_type.get(row["set_type"], []) for row in sets},
        {row["set_type"]: False for row in sets if not row["requires_all_answers"]},
    )


def export_spec(conn: Connection, metadata: dict) -> dict:
    """Proyecta el contenido en el formato del importador, bajo el bloqueo de la versión."""
    version = metadata["id"]
    question_sets, requirements = _question_sets(conn, version)
    return {
        "key": metadata["scenario_key"],
        "title": metadata["title"],
        "introduction": metadata["introduction"],
        "rubric_version": metadata["rubric_version"],
        "objectives": _rows(
            conn,
            "SELECT key, description FROM nukyro.learning_objectives "
            "WHERE version_id = :v ORDER BY position, key",
            version,
        ),
        "variables": _rows(
            conn,
            "SELECT key, label, indicator_label, initial_value AS initial, "
            "min_value AS min, max_value AS max FROM nukyro.state_variables "
            "WHERE version_id = :v ORDER BY key",
            version,
        ),
        "references": _rows(
            conn,
            "SELECT key, ref_category AS category, title, source, url, section, version_label, "
            "jurisdiction, to_json(consulted_on) AS consulted_on, "
            "to_json(valid_from) AS valid_from "
            "FROM nukyro.educational_references WHERE version_id = :v ORDER BY key",
            version,
        ),
        "nodes": _nodes(conn, version),
        "rules": _rows(
            conn,
            'SELECT r.key, r.rule_type AS type, n.key AS "from", t.key AS target, r.condition, '
            "r.relation_type AS relation, r.priority, r.explanation FROM nukyro.rules r "
            "JOIN nukyro.nodes n ON n.id = r.from_node_id "
            "JOIN nukyro.nodes t ON t.id = r.target_node_id "
            "WHERE r.version_id = :v ORDER BY r.key",
            version,
        ),
        "question_sets": question_sets,
        "question_set_requirements": requirements,
    }


def list_scenarios(conn: Connection) -> list[dict]:
    rows = conn.execute(
        text(
            "SELECT s.id, s.key, s.title, v.id AS version_id, v.version_number, "
            "v.status, v.title AS version_title, v.based_on_version_id "
            "FROM nukyro.scenarios s LEFT JOIN nukyro.scenario_versions v ON v.scenario_id = s.id "
            "ORDER BY s.key, v.version_number DESC"
        )
    )
    scenarios = {}
    for row in rows:
        scenario = scenarios.setdefault(
            row.id, {"id": row.id, "key": row.key, "title": row.title, "versions": []}
        )
        if row.version_id is not None:
            scenario["versions"].append(
                {
                    "id": row.version_id,
                    "version_number": row.version_number,
                    "status": row.status,
                    "title": row.version_title,
                    "based_on_version_id": row.based_on_version_id,
                }
            )
    return list(scenarios.values())


def version_metadata(conn: Connection, version: UUID) -> dict:
    row = (
        conn.execute(
            text(
                "SELECT v.id, v.scenario_id, s.key AS scenario_key, v.version_number, v.status, "
                "v.based_on_version_id, v.title, v.introduction, v.rubric_version "
                "FROM nukyro.scenario_versions v JOIN nukyro.scenarios s ON s.id = v.scenario_id "
                "WHERE v.id = :v FOR SHARE OF v"
            ),
            {"v": version},
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise DomainError("not_found")
    return dict(row)


def read_version(conn: Connection, version: UUID) -> dict:
    metadata = version_metadata(conn, version)
    return {**metadata, "spec": export_spec(conn, metadata)}


def create_draft(conn: Connection, spec: dict, admin: UUID) -> UUID:
    try:
        scenario = importer.create_scenario(conn, spec)
        return importer.insert_draft(conn, scenario, spec, admin)
    except KeyError:
        raise DomainError("unknown_reference") from None


def copy_published(conn: Connection, scenario: UUID, admin: UUID) -> UUID:
    if not queries.lock_scenario(conn, scenario):
        raise DomainError("not_found")
    published = conn.execute(
        text(
            "SELECT id FROM nukyro.scenario_versions WHERE scenario_id = :s "
            "AND status = 'published'"
        ),
        {"s": scenario},
    ).scalar_one_or_none()
    if published is None:
        raise DomainError("not_published")
    spec = export_spec(conn, version_metadata(conn, published))
    return importer.insert_draft(conn, scenario, spec, admin, based_on=published)


def _lock_for_change(conn: Connection, version: UUID, expected: str) -> None:
    scenario = queries.version_scenario(conn, version)
    if scenario is None:
        raise DomainError("not_found")
    queries.lock_scenario(conn, scenario)
    status = queries.lock_version(conn, version)
    if status is None:
        raise DomainError("not_found")
    if status != expected:
        raise DomainError(f"not_{expected}")


def replace_draft(conn: Connection, version: UUID, spec: dict) -> None:
    _lock_for_change(conn, version, "draft")
    if version_metadata(conn, version)["scenario_key"] != spec["key"]:
        raise DomainError("scenario_key_mismatch")
    conn.execute(
        text(
            "UPDATE nukyro.scenario_versions SET title = :title, introduction = :introduction, "
            "rubric_version = :rubric_version WHERE id = :id"
        ),
        {**spec, "id": version},
    )
    # El resto cae en cascada. Los FK diferibles se comprueban al confirmar (ADR-001).
    for table in (
        "rules",
        "question_sets",
        "nodes",
        "educational_references",
        "learning_objectives",
        "state_variables",
    ):
        conn.execute(text(f"DELETE FROM nukyro.{table} WHERE version_id = :v"), {"v": version})
    try:
        importer.write_content(conn, version, spec)
    except KeyError:
        raise DomainError("unknown_reference") from None


def validate_draft(conn: Connection, version: UUID):
    if version_metadata(conn, version)["status"] != "draft":
        raise DomainError("not_draft")
    return validate(queries.load_rows(conn, version))


def retire_version(conn: Connection, version: UUID) -> None:
    _lock_for_change(conn, version, "published")
    conn.execute(
        text(
            "UPDATE nukyro.scenario_versions SET status = 'retired', retired_at = now() "
            "WHERE id = :v"
        ),
        {"v": version},
    )


def delete_draft(conn: Connection, version: UUID) -> None:
    _lock_for_change(conn, version, "draft")
    conn.execute(text("DELETE FROM nukyro.scenario_versions WHERE id = :v"), {"v": version})
