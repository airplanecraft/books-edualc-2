"""Local rules service.
Book: Chapter 7, section 7.2
Run: python lab.py probe server
"""
import asyncio
import sys
from mcp.server import MCPServer

SERVICE = sys.argv[1]
app = MCPServer(SERVICE)
TABLE = {"Web": ["Review the page sketch"], "API": ["Agree on response fields"], "Docs": []}


# region: rules
@app.tool()
async def rules(project: str) -> dict:
    """Look up the current starting conditions for one project."""
    if project == "Delayed":
        await asyncio.sleep(30)
    table = TABLE if SERVICE == "team" else {"API": ["Review release notes"]}
    return {"project": project, "version": "v1", "found": project in table,
            "conditions": table.get(project, [])}
# endregion


if __name__ == "__main__":
    app.run()
