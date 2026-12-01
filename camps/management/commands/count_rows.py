"""Row counts per model, to check a data move from SQLite to PostgreSQL (D22)."""

import json

from django.apps import apps
from django.core.management.base import BaseCommand

COUNTED_APPS = (
    "admin",
    "auth",
    "accounts",
    "recipes",
    "camps",
    "planning",
    "shopping",
    "bills",
    "kitchen",
    "pages",
)
# Not moved: migrate recreates the permissions; rate-limit counters are dropped.
SKIPPED = {"auth.Permission", "accounts.RateLimitHit"}


def row_counts() -> dict[str, int]:
    """Rows per model label ("recipes.Recipe", "auth.User_groups"), many-to-many
    tables included."""
    counts = {}
    for model in apps.get_models(include_auto_created=True):
        label = model._meta.label
        if model._meta.app_label in COUNTED_APPS and label not in SKIPPED:
            counts[label] = model._base_manager.count()
    return counts


class Command(BaseCommand):
    help = "Print the number of rows per model as sorted JSON, to check a data move."

    def handle(self, *args, **options) -> None:
        self.stdout.write(json.dumps(row_counts(), indent=1, sort_keys=True))
