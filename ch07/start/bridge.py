"""Start a local child and query its declared tools.
Book: Chapter 7, section 7.3
Run: python lab.py probe rules
"""
import asyncio
import json
import sys
from pathlib import Path
from mcp import Client, StdioServerParameters


# region: request
async def request(service, project=None):
    if service not in ("team", "archive"):
        raise ValueError("unknown service")
    path = Path(__file__).with_name("server.py").resolve()
    params = StdioServerParameters(
        command=sys.executable, args=[str(path), service])
    async with Client(params) as session:
        tools = await session.list_tools()
        if project is None:
            return {t.name: t.input_schema for t in tools.tools}
        result = await session.call_tool("rules", {"project": project})
        if result.is_error:
            raise ValueError("service refused lookup")
        return json.loads(result.content[0].text)
# endregion


async def disconnect():
    try:
        await asyncio.wait_for(request("team", "Delayed"), timeout=2)
    except TimeoutError:
        print("deadline expired; discard old conditions")
    print(await request("team", "API"))
