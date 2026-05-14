# SQLite Lab MCP Server

Lab submission for building a FastMCP server backed by SQLite. The server exposes:

- `search`
- `insert`
- `aggregate`

It also exposes MCP resources for full schema inspection and per-table schema lookup.

Additional submission docs:

- [REPORT.md](/home/thinhtt/Day26-Track3-MCP-tool-integration/REPORT.md)
- [SUBMISSION_EVIDENCE.md](/home/thinhtt/Day26-Track3-MCP-tool-integration/SUBMISSION_EVIDENCE.md)

## Repository Checklist

- [x] FastMCP server implementation
- [x] SQLite schema and reproducible seed data
- [x] `search` tool with filters, ordering, and pagination
- [x] `insert` tool with validation and inserted payload
- [x] `aggregate` tool with `count`, `avg`, `sum`, `min`, `max`
- [x] `schema://database` resource
- [x] `schema://table/{table_name}` resource template
- [x] Validation for invalid table names, columns, operators, empty inserts, and bad metrics
- [x] Repeatable verification script
- [x] Automated tests
- [x] MCP Inspector helper script
- [x] Example MCP client configuration
- [x] Verified MCP client smoke test script

## Project Structure

```text
implementation/
  db.py
  init_db.py
  mcp_server.py
  sqlite_lab.db
  start_inspector.sh
  verify_server.py
  client_smoke_test.py
  tests/
    test_server.py
pyproject.toml
Rubric.md
Tips.md
```

## Data Model

The database contains three related tables:

- `students`
- `courses`
- `enrollments`

This supports the required demo flows:

- search students in cohort `A1`
- insert a new student
- count rows
- compute average score by cohort
- read full database schema
- read schema for a single table
- show validation errors for bad requests

## Setup

### 1. Create and activate a virtual environment

```bash
cd /ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install .[dev]
```

### 3. Initialize the database

```bash
python3 implementation/init_db.py
```

This creates `implementation/sqlite_lab.db` with deterministic schema and seed data.

## Run the MCP Server

Default stdio transport:

```bash
python3 implementation/mcp_server.py
```

The server name is `SQLite Lab MCP Server`.

## Tool Reference

### `search`

Purpose: query rows safely with validated table names, column names, filters, sorting, and pagination.

Example payload:

```json
{
  "table": "students",
  "filters": [
    { "column": "cohort", "operator": "eq", "value": "A1" }
  ],
  "columns": ["name", "score"],
  "order_by": "score",
  "descending": true,
  "limit": 10,
  "offset": 0
}
```

Supported filter operators:

- `eq`
- `ne`
- `gt`
- `gte`
- `lt`
- `lte`
- `like`
- `in`

### `insert`

Purpose: insert a validated row into a known table.

Example payload:

```json
{
  "table": "students",
  "values": {
    "name": "Fiona Ho",
    "cohort": "A1",
    "age": 24,
    "score": 90.25
  }
}
```

### `aggregate`

Purpose: run `count`, `avg`, `sum`, `min`, or `max` queries with optional filters and grouping.

Example payload:

```json
{
  "table": "students",
  "metric": "avg",
  "column": "score",
  "group_by": ["cohort"]
}
```

## Resource Reference

### Full schema resource

- URI: `schema://database`

### Single table schema resource template

- URI: `schema://table/{table_name}`
- Example: `schema://table/students`

## Validation and Safety

The implementation rejects:

- unknown tables
- unknown columns
- unsupported filter operators
- unsupported aggregate metrics
- missing aggregate target columns when required
- empty insert payloads

Safety notes:

- all data values are sent through parameterized placeholders
- SQL identifiers are only accepted after explicit validation against schema metadata
- SQL is never built from unchecked raw user input

## Verification

### Automated tests

```bash
pytest
```

Tests cover:

- search with filters, ordering, and pagination
- insert behavior
- aggregate behavior
- invalid columns and operators
- schema resources
- structured tool error responses

### Repeatable verification script

```bash
python3 implementation/verify_server.py
```

This script demonstrates:

1. server metadata
2. tool discovery list
3. resource discovery list
4. successful `search`
5. successful `insert`
6. successful `aggregate`
7. schema resource output
8. invalid request handling

### Verified MCP client smoke test

```bash
python3 implementation/client_smoke_test.py
```

This uses the official `fastmcp.Client` against a temporary local HTTP transport and verifies:

1. client connection succeeds
2. tool discovery succeeds
3. resource discovery succeeds
4. resource template discovery succeeds
5. a real `search` tool call succeeds
6. a real `schema://table/students` resource read succeeds

### MCP Inspector

```bash
cd implementation
chmod +x start_inspector.sh
./start_inspector.sh
```

Inspector checklist:

- tools appear with schemas
- resources appear
- valid tool call succeeds
- invalid tool call returns a clear error

## Client Configuration Examples

Use the exact Python interpreter where `fastmcp` is installed. In this repo, the verified built-in client path is `python3 implementation/client_smoke_test.py`.

### Codex

Add to `~/.codex/config.toml`:

```toml
[mcp_servers.sqlite_lab]
command = "/ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/.venv/bin/python"
args = ["/ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/implementation/mcp_server.py"]
```

Suggested project instruction:

```md
Use the `sqlite_lab` MCP server whenever database schema context or SQL-backed record lookup is needed.
```

### Claude Code

Example `.mcp.json`:

```json
{
  "mcpServers": {
    "sqlite-lab": {
      "type": "stdio",
      "command": "/ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/.venv/bin/python",
      "args": ["/ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/implementation/mcp_server.py"],
      "env": {}
    }
  }
}
```

### Gemini CLI

```bash
gemini mcp add sqlite-lab \
  /ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/.venv/bin/python \
  /ABSOLUTE/PATH/TO/Day26-Track3-MCP-tool-integration/implementation/mcp_server.py \
  --description "SQLite lab FastMCP server" \
  --timeout 10000
```

Then verify:

```bash
gemini mcp list
gemini --allowed-mcp-server-names sqlite-lab --yolo -p "Use the sqlite-lab MCP server and show me the top 2 students by score."
```

## Suggested Demo Script

For a 2-minute demo video or screenshots, show:

1. `python3 implementation/init_db.py`
2. `python3 implementation/mcp_server.py`
3. Inspector or a client discovering `search`, `insert`, `aggregate`
4. `schema://database`
5. `schema://table/students`
6. one valid search call
7. one valid insert call
8. one valid aggregate call
9. one invalid call with a clear error

## Notes

- The server is designed around SQLite but keeps database logic isolated in `implementation/db.py` so a PostgreSQL adapter can be added later.
- `verify_server.py` provides a quick grading path even before connecting a full MCP client.
