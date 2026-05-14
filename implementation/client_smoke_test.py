from __future__ import annotations

import anyio
from fastmcp import Client
from fastmcp.utilities.tests import run_server_async

from mcp_server import mcp


async def main() -> int:
    async with run_server_async(mcp, transport="http") as url:
        print(f"Client connected to: {url}")

        async with Client(url) as client:
            tools = await client.list_tools()
            print("Discovered tools:", [tool.name for tool in tools])

            resources = await client.list_resources()
            print("Discovered resources:", [str(resource.uri) for resource in resources])

            templates = await client.list_resource_templates()
            print("Discovered resource templates:", [template.uriTemplate for template in templates])

            search_result = await client.call_tool(
                "search",
                {
                    "table": "students",
                    "limit": 2,
                    "order_by": "score",
                    "descending": True,
                },
            )
            print("Search tool call succeeded:", type(search_result).__name__)

            table_resource = await client.read_resource("schema://table/students")
            print("Single table resource items:", len(table_resource))

    return 0


if __name__ == "__main__":
    raise SystemExit(anyio.run(main))
