FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY gme ./gme
RUN pip install --no-cache-dir '.[api,mcp]' && useradd -m -u 10001 app && mkdir /data && chown app:app /data
USER 10001
ENV GME_DB=/data/gme.db PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["uvicorn","gme.api:create_app","--factory","--host","0.0.0.0","--port","8080","--workers","1"]
