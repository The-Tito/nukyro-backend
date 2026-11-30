-- Roles de Nukyro en RDS (E9, D-50). Equivale a compose/db-init.sh, que en local corre como
-- superusuario. En RDS el maestro no es superusuario: tiene CREATEROLE, y en PostgreSQL 16 necesita
-- ser miembro del owner para cederle la base. Lo corre una sola vez deploy/servidor.sh iniciar-base.
\set ON_ERROR_STOP on

CREATE ROLE :"owner_user" LOGIN NOSUPERUSER NOCREATEROLE NOCREATEDB PASSWORD :'owner_pw';
GRANT :"owner_user" TO CURRENT_USER;
ALTER DATABASE :"DBNAME" OWNER TO :"owner_user";

CREATE ROLE nukyro_api NOLOGIN;
CREATE ROLE nukyro_admin NOLOGIN;
CREATE ROLE nukyro_jobs NOLOGIN;
CREATE ROLE nukyro_analytics NOLOGIN;

CREATE ROLE :"api_user" LOGIN PASSWORD :'api_pw' IN ROLE nukyro_api;
CREATE ROLE :"admin_user" LOGIN PASSWORD :'admin_pw' IN ROLE nukyro_admin;
CREATE ROLE :"jobs_user" LOGIN PASSWORD :'jobs_pw' IN ROLE nukyro_jobs;
CREATE ROLE :"analytics_user" LOGIN PASSWORD :'analytics_pw' IN ROLE nukyro_analytics;

REVOKE CONNECT ON DATABASE :"DBNAME" FROM PUBLIC;
-- El maestro conserva la conexión para operar (restaurar, revisar), además de los cuatro usuarios
GRANT CONNECT ON DATABASE :"DBNAME" TO CURRENT_USER, :"api_user", :"admin_user", :"jobs_user", :"analytics_user";
