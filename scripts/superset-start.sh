#!/bin/sh
set -e

pip install duckdb duckdb-engine

PYVER=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
mkdir -p "/app/.venv/lib/python${PYVER}/site-packages"
printf '%s\n' "/usr/local/lib/python${PYVER}/site-packages" > "/app/.venv/lib/python${PYVER}/site-packages/_global_site_packages.pth"

export SUPERSET_CONFIG_PATH="${SUPERSET_CONFIG_PATH:-/app/pythonpath_dev/superset_config.py}"
export SUPERSET_SECRET_KEY="${SUPERSET_SECRET_KEY:?Set SUPERSET_SECRET_KEY}"

/app/.venv/bin/superset db upgrade
/app/.venv/bin/superset fab create-admin \
  --username "${SUPERSET_ADMIN_USERNAME:-admin}" \
  --firstname "${SUPERSET_ADMIN_FIRSTNAME:-Admin}" \
  --lastname "${SUPERSET_ADMIN_LASTNAME:-User}" \
  --email "${SUPERSET_ADMIN_EMAIL:-admin@example.com}" \
  --password "${SUPERSET_ADMIN_PASSWORD:?Set SUPERSET_ADMIN_PASSWORD}" || true
/app/.venv/bin/superset init
/app/.venv/bin/superset run -h 0.0.0.0 -p 8088 --with-threads
