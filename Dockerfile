# Multi-stage, minimal base, non-root, no secrets in image
FROM python:3.11-slim AS build
WORKDIR /w
COPY app/requirements.txt .
RUN pip install --no-cache-dir --target=/deps -r requirements.txt

FROM python:3.11-slim
ENV PYTHONPATH=/deps PYTHONUNBUFFERED=1 DB_PATH=/data/helpdesk.db
# patch OS packages; drop pip/setuptools/wheel (not needed at runtime, shrinks attack surface)
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
    && pip uninstall -y pip setuptools wheel || true
RUN useradd -u 10001 -r -s /usr/sbin/nologin app && mkdir /data && chown 10001 /data
COPY --from=build /deps /deps
COPY app/app.py /app/app.py
USER 10001
EXPOSE 8080
CMD ["python", "/app/app.py"]
