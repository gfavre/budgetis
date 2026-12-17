FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
# Install exactly the versions pinned in uv.lock (what the tests ran against).
# A plain `uv pip install .` re-resolves from pyproject.toml and silently
# picks newer releases whenever this layer is rebuilt.
RUN uv export --frozen --no-dev --group prod --no-hashes --no-emit-project -o /tmp/requirements.txt && \
    uv pip install --system --no-cache -r /tmp/requirements.txt && \
    rm /tmp/requirements.txt

COPY . .

# Le module celery_app est bien dans config/
CMD ["celery", "-A", "config.celery_app", "worker", "-l", "info"]
