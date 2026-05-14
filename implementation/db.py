from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class ValidationError(Exception):
    """Raised when a request cannot be safely executed."""


class SQLiteAdapter:
    SUPPORTED_OPERATORS = {
        "eq": "=",
        "ne": "!=",
        "gt": ">",
        "gte": ">=",
        "lt": "<",
        "lte": "<=",
        "like": "LIKE",
        "in": "IN",
    }
    SUPPORTED_METRICS = {"count", "avg", "sum", "min", "max"}

    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def list_tables(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            ).fetchall()
        return [row["name"] for row in rows]

    def get_table_schema(self, table: str) -> dict[str, Any]:
        table_name = self._validate_table(table)
        with self.connect() as connection:
            rows = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
        return {
            "table": table_name,
            "columns": [
                {
                    "cid": row["cid"],
                    "name": row["name"],
                    "type": row["type"],
                    "notnull": bool(row["notnull"]),
                    "default": row["dflt_value"],
                    "primary_key": bool(row["pk"]),
                }
                for row in rows
            ],
        }

    def search(
        self,
        table: str,
        columns: list[str] | None = None,
        filters: list[dict[str, Any]] | None = None,
        limit: int = 20,
        offset: int = 0,
        order_by: str | None = None,
        descending: bool = False,
    ) -> dict[str, Any]:
        table_name = self._validate_table(table)
        schema = self.get_table_schema(table_name)
        valid_columns = {column["name"] for column in schema["columns"]}

        if columns:
            selected_columns = [self._validate_column(column, valid_columns) for column in columns]
        else:
            selected_columns = [column["name"] for column in schema["columns"]]

        limit = self._validate_non_negative_integer(limit, "limit", minimum=1)
        offset = self._validate_non_negative_integer(offset, "offset")

        where_sql, parameters = self._build_where_clause(filters or [], valid_columns)

        order_sql = ""
        if order_by is not None:
            column_name = self._validate_column(order_by, valid_columns)
            direction = "DESC" if descending else "ASC"
            order_sql = f" ORDER BY {column_name} {direction}"

        query = (
            f"SELECT {', '.join(selected_columns)} FROM {table_name}"
            f"{where_sql}{order_sql} LIMIT ? OFFSET ?"
        )
        parameters.extend([limit, offset])

        with self.connect() as connection:
            rows = connection.execute(query, parameters).fetchall()

        return {
            "table": table_name,
            "columns": selected_columns,
            "limit": limit,
            "offset": offset,
            "row_count": len(rows),
            "rows": [dict(row) for row in rows],
        }

    def insert(self, table: str, values: dict[str, Any]) -> dict[str, Any]:
        table_name = self._validate_table(table)
        if not values:
            raise ValidationError("Insert payload must not be empty.")

        schema = self.get_table_schema(table_name)
        valid_columns = {column["name"] for column in schema["columns"]}
        payload = {
            self._validate_column(column, valid_columns): value for column, value in values.items()
        }

        columns = list(payload.keys())
        placeholders = ", ".join("?" for _ in columns)
        query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

        with self.connect() as connection:
            cursor = connection.execute(query, [payload[column] for column in columns])
            connection.commit()
            inserted_id = cursor.lastrowid

        response: dict[str, Any] = {
            "table": table_name,
            "inserted": payload,
            "inserted_id": inserted_id,
        }
        if "id" not in payload:
            response["inserted"]["id"] = inserted_id
        return response

    def aggregate(
        self,
        table: str,
        metric: str,
        column: str | None = None,
        filters: list[dict[str, Any]] | None = None,
        group_by: list[str] | None = None,
    ) -> dict[str, Any]:
        table_name = self._validate_table(table)
        metric_name = metric.lower()
        if metric_name not in self.SUPPORTED_METRICS:
            raise ValidationError(
                f"Unsupported metric '{metric}'. Supported metrics: {sorted(self.SUPPORTED_METRICS)}"
            )

        schema = self.get_table_schema(table_name)
        valid_columns = {column_info["name"] for column_info in schema["columns"]}
        group_columns = [
            self._validate_column(group_column, valid_columns) for group_column in (group_by or [])
        ]

        if metric_name == "count":
            metric_expression = "COUNT(*)"
            metric_target = None
        else:
            if not column:
                raise ValidationError(f"Metric '{metric_name}' requires a target column.")
            metric_target = self._validate_column(column, valid_columns)
            metric_expression = f"{metric_name.upper()}({metric_target})"

        where_sql, parameters = self._build_where_clause(filters or [], valid_columns)

        select_parts = list(group_columns)
        select_parts.append(f"{metric_expression} AS value")
        query = f"SELECT {', '.join(select_parts)} FROM {table_name}{where_sql}"
        if group_columns:
            query += f" GROUP BY {', '.join(group_columns)}"

        with self.connect() as connection:
            rows = connection.execute(query, parameters).fetchall()

        return {
            "table": table_name,
            "metric": metric_name,
            "column": metric_target,
            "group_by": group_columns,
            "row_count": len(rows),
            "rows": [dict(row) for row in rows],
        }

    def database_schema(self) -> dict[str, Any]:
        return {
            "tables": [self.get_table_schema(table_name) for table_name in self.list_tables()]
        }

    def _validate_table(self, table: str) -> str:
        if not isinstance(table, str) or not table.strip():
            raise ValidationError("Table name must be a non-empty string.")
        if table not in self.list_tables():
            raise ValidationError(f"Unknown table '{table}'.")
        return table

    def _validate_column(self, column: str, valid_columns: set[str]) -> str:
        if not isinstance(column, str) or not column.strip():
            raise ValidationError("Column name must be a non-empty string.")
        if column not in valid_columns:
            raise ValidationError(f"Unknown column '{column}'.")
        return column

    def _validate_non_negative_integer(
        self, value: Any, field_name: str, minimum: int = 0
    ) -> int:
        if not isinstance(value, int) or value < minimum:
            comparator = f">= {minimum}"
            raise ValidationError(f"Field '{field_name}' must be an integer {comparator}.")
        return value

    def _build_where_clause(
        self, filters: list[dict[str, Any]], valid_columns: set[str]
    ) -> tuple[str, list[Any]]:
        clauses: list[str] = []
        parameters: list[Any] = []

        for index, item in enumerate(filters):
            if not isinstance(item, dict):
                raise ValidationError(f"Filter at index {index} must be an object.")

            column = self._validate_column(item.get("column"), valid_columns)
            operator = item.get("operator", "eq")
            if operator not in self.SUPPORTED_OPERATORS:
                raise ValidationError(
                    f"Unsupported operator '{operator}'. Supported operators: {sorted(self.SUPPORTED_OPERATORS)}"
                )

            sql_operator = self.SUPPORTED_OPERATORS[operator]
            value = item.get("value")

            if operator == "in":
                if not isinstance(value, list) or not value:
                    raise ValidationError("Operator 'in' requires a non-empty list value.")
                placeholders = ", ".join("?" for _ in value)
                clauses.append(f"{column} IN ({placeholders})")
                parameters.extend(value)
            else:
                clauses.append(f"{column} {sql_operator} ?")
                parameters.append(value)

        if not clauses:
            return "", parameters

        return " WHERE " + " AND ".join(clauses), parameters
