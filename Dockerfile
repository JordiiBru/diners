FROM python:3.15.2-alpine3.24

# Només biblioteca estàndard: no cal instal·lar res
COPY server.py index.html /app/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=8080

# Al clúster corre com a uid 1000 (propietari de la carpeta de dades)
USER 1000:1000
EXPOSE 8080
CMD ["python", "/app/server.py"]
