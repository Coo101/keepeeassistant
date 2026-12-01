"""count_rows: row counts per model, to check a data move (D22)."""

import io
import json

import pytest
from django.core.management import call_command

from camps.management.commands.count_rows import row_counts
from tests.factories import make_recipe

pytestmark = pytest.mark.django_db


def test_counts_recipes() -> None:
    make_recipe("Spaghetti")
    make_recipe("Chili")
    assert row_counts()["recipes.Recipe"] == 2


def test_counts_many_to_many_tables() -> None:
    assert "auth.User_groups" in row_counts()


def test_skips_rows_that_are_not_moved() -> None:
    counts = row_counts()
    for label in (
        "auth.Permission",
        "accounts.RateLimitHit",
        "contenttypes.ContentType",
        "sessions.Session",
    ):
        assert label not in counts


def test_command_prints_sorted_json() -> None:
    make_recipe("Soep")
    out = io.StringIO()
    call_command("count_rows", stdout=out)
    printed = json.loads(out.getvalue())
    assert printed == row_counts()
    assert list(printed) == sorted(printed)
