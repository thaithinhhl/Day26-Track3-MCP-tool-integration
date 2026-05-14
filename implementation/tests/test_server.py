from __future__ import annotations

import json

import pytest

from db import SQLiteAdapter, ValidationError
from init_db import create_database
from mcp_server import aggregate, database_schema, insert, search, table_schema


@pytest.fixture()
def adapter(tmp_path):
    db_path = tmp_path / "lab.db"
    create_database(db_path)
    return SQLiteAdapter(db_path)


def test_search_filters_and_pagination(adapter: SQLiteAdapter):
    result = adapter.search(
        table="students",
        filters=[{"column": "cohort", "operator": "eq", "value": "A1"}],
        columns=["name", "score"],
        order_by="score",
        descending=True,
        limit=1,
        offset=0,
    )
    assert result["row_count"] == 1
    assert result["rows"][0]["name"] == "Bao Tran"


def test_insert_returns_generated_id(adapter: SQLiteAdapter):
    result = adapter.insert(
        table="students",
        values={"name": "Gia Truong", "cohort": "D4", "age": 22, "score": 87.0},
    )
    assert result["inserted_id"] > 0
    assert result["inserted"]["id"] == result["inserted_id"]


def test_aggregate_group_by(adapter: SQLiteAdapter):
    result = adapter.aggregate(
        table="students",
        metric="avg",
        column="score",
        group_by=["cohort"],
    )
    assert result["row_count"] == 3
    assert any(row["cohort"] == "A1" for row in result["rows"])


def test_invalid_column_is_rejected(adapter: SQLiteAdapter):
    with pytest.raises(ValidationError):
        adapter.search(
            table="students",
            filters=[{"column": "unknown_column", "operator": "eq", "value": 1}],
        )


def test_invalid_operator_is_rejected(adapter: SQLiteAdapter):
    with pytest.raises(ValidationError):
        adapter.search(
            table="students",
            filters=[{"column": "score", "operator": "contains", "value": 90}],
        )


def test_schema_resources_render_json():
    payload = json.loads(database_schema())
    assert "tables" in payload

    student_schema = json.loads(table_schema("students"))
    assert student_schema["table"] == "students"


def test_tools_return_structured_errors():
    error_result = search(table="missing_table")
    assert error_result["ok"] is False

    aggregate_error = aggregate(table="students", metric="median", column="score")
    assert aggregate_error["ok"] is False

    insert_error = insert(table="students", values={})
    assert insert_error["ok"] is False
