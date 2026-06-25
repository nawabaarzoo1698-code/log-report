FROM python:3.12.3-slim@sha256:afc139a0a640942491ec481ad8dda10f2c5b753f5c969393b12480155fe15a63

WORKDIR /app

RUN python -m pip install --no-cache-dir pytest

COPY access.log /app/access.log
