from __future__ import annotations

import json
from pathlib import Path

from db import SQLiteAdapter, ValidationError
from init_db import DB_PATH, create_database
from mcp_server import RESOURCE_URIS, SERVER_NAME, TOOL_NAMES, database_schema, table_schema


def main() -> int:
    create_database(DB_PATH)
    adapter = SQLiteAdapter(DB_PATH)

    print(f"Server name: {SERVER_NAME}")
    print(f"Database path: {Path(DB_PATH).resolve()}")
    print(f"Discovered tools: {', '.join(TOOL_NAMES)}")
    print(f"Discovered resources: {', '.join(RESOURCE_URIS)}")

    print("\n[1] Search A1 students")
    print(
        json.dumps(
            adapter.search(
                table="students",
                filters=[{"column": "cohort", "operator": "eq", "value": "A1"}],
                order_by="score",
                descending=True,
            ),
            indent=2,
        )
    )

    print("\n[2] Insert a student")
    print(
        json.dumps(
            adapter.insert(
                table="students",
                values={"name": "Fiona Ho", "cohort": "A1", "age": 24, "score": 90.25},
            ),
            indent=2,
        )
    )

    print("\n[3] Aggregate average score by cohort")
    print(
        json.dumps(
            adapter.aggregate(
                table="students",
                metric="avg",
                column="score",
                group_by=["cohort"],
            ),
            indent=2,
        )
    )

    print("\n[4] Full schema resource")
    print(database_schema())

    print("\n[5] Single table schema resource")
    print(table_schema("students"))

    print("\n[6] Invalid request example")
    try:
        adapter.search(table="students", filters=[{"column": "drop_table", "value": 1}])
    except ValidationError as error:
        print(json.dumps({"ok": False, "error": str(error)}, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
