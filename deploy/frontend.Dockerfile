# Imagen de la interfaz (D-48). El contexto es el clon de nukyro-frontend; este archivo vive en el
# backend para no modificar ese repositorio. Construye con `next build` y sirve con `next start`.
FROM node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1 NUKYO_PLAYGROUND_ENABLED=false NUKYRO_PREVIEW_ENABLED=false
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0
COPY --from=build --chown=1000:1000 /app ./
USER 1000
EXPOSE 3000
CMD ["node_modules/.bin/next", "start", "-p", "3000"]
