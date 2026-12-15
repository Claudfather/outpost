"""Optional official SDK test, real local stdio with no account or network."""

import asyncio
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from scripts import package_skill
from test_installed_reply import launch, provision, unpack


async def exercise(folder, request, command):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    server = StdioServerParameters(command=command[0], args=[*command[1:], "--mcp"], cwd=folder)
    async with stdio_client(server) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = await client.list_tools()
        if [tool.name for tool in tools.tools] != ["outpost_reply"]:
            raise AssertionError("unexpected tool list")
        results = []
        attempts = [
            {"request": request, "op": "inspect"},
            {"request": json.dumps(request)},
            {},
            {"request": dict(request, project_id="x" * 36)},
            {"request": dict(request, op="claim")},
            {"request": dict(request, project_id=request["message_id"])},
            {"request": request},
            {"request": dict(request, op="inspect")},
            {"request": request},
        ]
        for arguments in attempts:
            reply = await client.call_tool("outpost_reply", arguments)
            if reply.isError:
                raise AssertionError("tool failed")
            part, = reply.content
            if reply.structuredContent != {"result": part.text}:
                raise AssertionError("status representations disagree")
            results.append(part.text)
        return results


@unittest.skipUnless(find_spec("mcp"), "install contracts/v3/requirements-mcp.txt for stdio")
class ReplyMCP(unittest.TestCase):
    def test_stdio_round_trip_and_fresh_cli_reader(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            unpack(root, package_skill.build())
            owner, journal, binding, request = provision(root)
            command = launch(root, owner, journal, binding)
            results = asyncio.run(asyncio.wait_for(exercise(root, request, command), timeout=30))
            self.assertEqual(results, ["denied"] * 6 + ["reserved", "pending", "pending"])
            cli = subprocess.run(command, cwd=root, input=json.dumps(request), text=True,
                                 capture_output=True, timeout=10, check=True)
            self.assertEqual(json.loads(cli.stdout), {"status": "pending"})
