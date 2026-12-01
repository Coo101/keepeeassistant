"""Which database the settings pick (D22): PostgreSQL when POSTGRES_HOST is set,
SQLite in debug mode without it, and a refusal to start in production without it.

Settings are read once per process, so each case loads them in a subprocess.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (
    "import json, django; from django.conf import settings; "
    'print(json.dumps({**settings.DATABASES["default"]}, default=str))'
)
POSTGRES = {
    "POSTGRES_HOST": "db",
    "POSTGRES_DB": "keepee",
    "POSTGRES_USER": "keepee",
    "POSTGRES_PASSWORD": "x",
}


def _load(env: dict[str, str]) -> subprocess.CompletedProcess:
    """Load config.settings with only these database variables. Setting every
    POSTGRES_* (empty by default) keeps the developer's .env out: python-dotenv
    never overrides a variable that is already set."""
    full = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings",
        "DJANGO_SECRET_KEY": "test-only-not-a-secret",
        "POSTGRES_HOST": "",
        "POSTGRES_PORT": "",
        "POSTGRES_DB": "",
        "POSTGRES_USER": "",
        "POSTGRES_PASSWORD": "",
        **env,
    }
    return subprocess.run(
        [sys.executable, "-c", SCRIPT],
        cwd=ROOT,
        env=full,
        capture_output=True,
        text=True,
        timeout=60,
    )


def _database(env: dict[str, str]) -> dict:
    result = _load(env)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_debug_without_postgres_uses_sqlite() -> None:
    database = _database({"DJANGO_DEBUG": "1"})
    assert database["ENGINE"] == "django.db.backends.sqlite3"
    assert database["OPTIONS"]["transaction_mode"] == "IMMEDIATE"
    assert database["OPTIONS"]["timeout"] == 20


def test_credentials_without_host_stay_on_sqlite() -> None:
    env = {**POSTGRES, "POSTGRES_HOST": "", "DJANGO_DEBUG": "1"}
    assert _database(env)["ENGINE"] == "django.db.backends.sqlite3"


def test_empty_host_counts_as_unset() -> None:
    env = {**POSTGRES, "POSTGRES_HOST": "  ", "DJANGO_DEBUG": "1"}
    assert _database(env)["ENGINE"] == "django.db.backends.sqlite3"


def test_postgres_host_selects_postgres() -> None:
    database = _database({**POSTGRES, "DJANGO_DEBUG": "0"})
    assert database["ENGINE"] == "django.db.backends.postgresql"
    assert database["HOST"] == "db"
    assert database["PORT"] == "5432"
    assert database["NAME"] == "keepee"
    assert database["USER"] == "keepee"
    assert database["CONN_MAX_AGE"] == 60
    assert database["CONN_HEALTH_CHECKS"] is True


def test_postgres_port_can_be_set() -> None:
    database = _database({**POSTGRES, "POSTGRES_PORT": "6543", "DJANGO_DEBUG": "0"})
    assert database["PORT"] == "6543"


def test_production_without_postgres_refuses_to_start() -> None:
    result = _load({"DJANGO_DEBUG": "0"})
    assert result.returncode != 0
    assert "POSTGRES_HOST" in result.stderr


def test_missing_postgres_credential_is_named() -> None:
    env = {**POSTGRES, "POSTGRES_PASSWORD": "", "DJANGO_DEBUG": "0"}
    result = _load(env)
    assert result.returncode != 0
    assert "POSTGRES_PASSWORD" in result.stderr
