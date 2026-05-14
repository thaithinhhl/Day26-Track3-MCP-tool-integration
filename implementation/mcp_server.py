from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastmcp import FastMCP

from db import SQLiteAdapter, ValidationError
from init_db import DB_PATH, create_database


SERVER_NAME = "SQLite Lab MCP Server"
TOOL_NAMES = ["search", "insert", "aggregate"]
RESOURCE_URIS = ["schema://database", "schema://table/{table_name}"]

if not Path(DB_PATH).exists():
    create_database(DB_PATH)

adapter = SQLiteAdapter(DB_PATH)
mcp = FastMCP(SERVER_NAME)


def _tool_error(error: Exception) -> dict[str, Any]:
    return {"ok": False, "error": str(error)}


@mcp.tool(name="search", description="Search rows with filters, ordering, and pagination.")
def search(
    table: str,
    filters: list[dict[str, Any]] | None = None,
    columns: list[str] | None = None,
    limit: int = 20,
    offset: int = 0,
    order_by: str | None = None,
    descending: bool = False,
) -> dict[str, Any]:
    try:
        result = adapter.search(
            table=table,
            columns=columns,
            filters=filters,
            limit=limit,
            offset=offset,
            order_by=order_by,
            descending=descending,
        )
    except ValidationError as error:
        return _tool_error(error)
    return {"ok": True, **result}


@mcp.tool(name="insert", description="Insert a row into a validated table.")
def insert(table: str, values: dict[str, Any]) -> dict[str, Any]:
    try:
        result = adapter.insert(table=table, values=values)
    except ValidationError as error:
        return _tool_error(error)
    return {"ok": True, **result}


@mcp.tool(name="aggregate", description="Run count, avg, sum, min, or max queries.")
def aggregate(
    table: str,
    metric: str,
    column: str | None = None,
    filters: list[dict[str, Any]] | None = None,
    group_by: list[str] | None = None,
) -> dict[str, Any]:
    try:
        result = adapter.aggregate(
            table=table,
            metric=metric,
            column=column,
            filters=filters,
            group_by=group_by,
        )
    except ValidationError as error:
        return _tool_error(error)
    return {"ok": True, **result}


@mcp.resource("schema://database")
def database_schema() -> str:
    return json.dumps(adapter.database_schema(), indent=2)


@mcp.resource("schema://table/{table_name}")
def table_schema(table_name: str) -> str:
    try:
        schema = adapter.get_table_schema(table_name)
    except ValidationError as error:
        return json.dumps({"ok": False, "error": str(error)}, indent=2)
    return json.dumps(schema, indent=2)


if __name__ == "__main__":
    mcp.run(show_banner=False)
