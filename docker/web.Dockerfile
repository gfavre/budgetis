FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install uv + netcat
RUN apt-get update && apt-get install -y netcat-openbsd gettext && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv


WORKDIR /app

RUN mkdir -p /app/media/imports/accounts

# Copier les fichiers de dépendances
COPY pyproject.toml uv.lock ./
# Install exactly the versions pinned in uv.lock (what the tests ran against).
# A plain `uv pip install .` re-resolves from pyproject.toml and silently
# picks newer releases whenever this layer is rebuilt.
RUN uv export --frozen --no-dev --group prod --no-hashes --no-emit-project -o /tmp/requirements.txt && \
    uv pip install --system --no-cache -r /tmp/requirements.txt && \
    rm /tmp/requirements.txt

# Copier le code
COPY . .

RUN chmod +x /app/docker/entrypoint.sh

# Collect static and compress at build time
ENV DJANGO_SETTINGS_MODULE=config.settings.production

RUN python manage.py collectstatic --noinput && \
    python manage.py compilemessages && \
    python manage.py compress --force

RUN adduser --system --no-create-home appuser && chown -R appuser /app
USER appuser

ENTRYPOINT ["/app/docker/entrypoint.sh"]

# Commande par défaut = Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
