FROM python:3.11-slim-bookworm

ARG MODE=dev
ENV MODE=$MODE

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -yq \
      build-essential \
      libpq-dev \
      gdal-bin \
      libgdal-dev \
      make \
      npm \
      cron \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY Pipfile Pipfile.lock ./
RUN python -m venv /opt/pipenv \
    && /opt/pipenv/bin/pip install --no-cache-dir pipenv==2026.14.1 \
    && /opt/pipenv/bin/pipenv verify \
    && if [ "$MODE" = production ]; then \
         /opt/pipenv/bin/pipenv requirements --hash > /tmp/requirements.txt; \
       else \
         /opt/pipenv/bin/pipenv requirements --dev --hash > /tmp/requirements.txt; \
       fi \
    && pip install --no-cache-dir --require-hashes -r /tmp/requirements.txt \
    && rm -rf /opt/pipenv /tmp/requirements.txt

COPY . /app
COPY etc/crontab /etc/crontab
RUN chmod 600 /etc/crontab

RUN cd frontend && npm ci && npm run build
