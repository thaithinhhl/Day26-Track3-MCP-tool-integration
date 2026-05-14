# Lab Report: Database MCP Server with FastMCP and SQLite

## 1. Objective

Build an MCP server with FastMCP and SQLite that exposes three tools:

- `search`
- `insert`
- `aggregate`

The server must also expose schema resources, validate requests safely, and be usable from at least one MCP client.

## 2. Implemented Components

### Server

- FastMCP server implemented in [implementation/mcp_server.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/mcp_server.py)
- SQLite adapter implemented in [implementation/db.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/db.py)
- Database initialization and seed data implemented in [implementation/init_db.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/init_db.py)

### Tools

- `search`: query rows with filters, ordering, limit, and offset
- `insert`: insert validated rows and return inserted payload
- `aggregate`: support `count`, `avg`, `sum`, `min`, `max`

### Resources

- `schema://database`
- `schema://table/{table_name}`

## 3. Database Design

The SQLite database contains:

- `students`
- `courses`
- `enrollments`

This schema supports all required demo cases in the lab, including search, insert, aggregate, and schema inspection.

## 4. Validation and Safety

The implementation rejects:

- unknown table names
- unknown column names
- unsupported filter operators
- invalid aggregate metrics
- aggregate requests without a required target column
- empty insert payloads

Safety approach:

- SQL values use parameterized placeholders
- identifiers are validated against schema metadata before query construction
- raw unchecked user input is not concatenated directly into SQL

## 5. Verification Performed

### Automated tests

Test file:

- [implementation/tests/test_server.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/tests/test_server.py)

Verified:

- search with filters, ordering, and pagination
- insert behavior
- aggregate behavior
- invalid columns and operators
- schema resources
- structured tool error handling

### Verification script

Script:

- [implementation/verify_server.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/verify_server.py)

Verified:

- server metadata
- tool discovery
- resource discovery
- successful tool calls
- invalid request response

### Client smoke test

Script:

- [implementation/client_smoke_test.py](/home/thinhtt/Day26-Track3-MCP-tool-integration/implementation/client_smoke_test.py)

Verified:

- MCP client connection to server
- tool discovery
- resource discovery
- resource template discovery
- successful `search` call
- successful `schema://table/students` read

## 6. Deliverables Included

- working FastMCP server
- SQLite database initializer and seed data
- required tools
- required resources
- validation and safe SQL patterns
- setup instructions
- verification instructions
- MCP client configuration examples
- Inspector helper script
- report file

## 7. Remaining Manual Submission Evidence

The following still need to be created manually for submission:

- short demo video, around 2 minutes
- screenshots from Inspector or client usage

Suggested capture flow is documented in [SUBMISSION_EVIDENCE.md](/home/thinhtt/Day26-Track3-MCP-tool-integration/SUBMISSION_EVIDENCE.md).
