# Submission Evidence Guide

Use this file as your checklist when recording video or taking screenshots.

## What To Submit

- GitHub repository link
- `README.md`
- `REPORT.md`
- short demo video, around 2 minutes
- screenshots if your instructor accepts them as supporting evidence

## Required Evidence To Capture

Capture these in video or screenshots:

1. Open the repo and show the project structure.
2. Show `README.md` and `REPORT.md`.
3. Run database initialization:

```bash
python3 implementation/init_db.py
```

4. Run automated tests:

```bash
pytest
```

5. Run verification script:

```bash
python3 implementation/verify_server.py
```

6. Show the MCP server starting:

```bash
python3 implementation/mcp_server.py
```

7. Show one MCP client test:

```bash
python3 implementation/client_smoke_test.py
```

8. Show at least one valid use case:
- search students in cohort `A1`
- insert a new student
- aggregate average score by cohort

9. Show at least one invalid request and clear error response.
10. Show schema access:
- `schema://database`
- `schema://table/students`

## Suggested 2-Minute Demo Flow

### Segment 1: Repo and setup

- Open repo root
- Show `README.md`
- Show `REPORT.md`
- Run `python3 implementation/init_db.py`

### Segment 2: Verification

- Run `pytest`
- Run `python3 implementation/verify_server.py`

### Segment 3: MCP evidence

- Run `python3 implementation/client_smoke_test.py`
- Point out:
  - discovered tools
  - discovered resources
  - successful tool call
  - successful schema read

## Screenshot Suggestions

Take these screenshots:

1. `pytest` all passed
2. output of `verify_server.py`
3. output of `client_smoke_test.py`
4. server start screen
5. if available, MCP Inspector with tools/resources visible

## Speaking Script

You can say this while recording:

1. "This lab implements a FastMCP server backed by SQLite."
2. "The server exposes three tools: search, insert, and aggregate."
3. "It also exposes two schema resources: full database schema and per-table schema."
4. "The implementation validates tables, columns, operators, aggregate metrics, and empty inserts."
5. "I will run tests and verification scripts, then show a client connecting to the MCP server."

## Final Check Before Submission

- repo is pushed to GitHub
- `README.md` is up to date
- `REPORT.md` is included
- video is recorded
- screenshots are saved
- no unnecessary cache or local artifacts are included in git
