FROM python:3.15.2-alpine3.24

# Només biblioteca estàndard: no cal instal·lar res
COPY server.py index.html manifest.webmanifest /app/
COPY icons /app/icons

# La versió la passa l'Action (--build-arg VERSION=0.5.4); en local queda "dev"
ARG VERSION=dev

ENV APP_VERSION=$VERSION \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=8080

# Corre com a uid 1000. La carpeta de dades ja hi pertany, perquè un volum
# nou (per exemple el de compose.yaml) s'hi pugui escriure sense tocar permisos.
RUN mkdir -p /data && chown 1000:1000 /data
USER 1000:1000
EXPOSE 8080
CMD ["python", "/app/server.py"]
