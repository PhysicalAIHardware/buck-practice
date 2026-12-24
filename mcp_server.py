#!/usr/bin/env python3
"""MCP server: lets an AI assistant ask the trained policy for a board and show it being built in KiCad.
It can make, replay, list and check the policy's boards. It cannot edit a board or open any other KiCad file."""
import sys, re, json, asyncio, pathlib
from mcp.server.mcpserver import MCPServer, Context
from mcp.server.mcpserver.exceptions import ToolError
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT/"kicad_live"))
import viewer
mcp = MCPServer("pcb-layout-policy", instructions="Makes buck converter boards (9 to 15 V in, 2.5 to 5 V out, 1 to 2.5 A) with a trained policy and shows them in KiCad. Results are simulations only: never tell the user a board is ready to order.")
BUSY = asyncio.Lock()

async def run(ctx, seconds, *args):
    """Runs one of the project's own programs, sending progress so the assistant does not give up waiting."""
    p = await asyncio.create_subprocess_exec(sys.executable, *map(str, args), cwd=ROOT, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT); job = asyncio.create_task(p.communicate()); t = 0
    try:
        while not (await asyncio.wait({job}, timeout=2))[0]:
            t += 2; await ctx.report_progress(min(t, seconds-1), seconds, "working")
            if t > 600: return 1, "Stopped after 10 minutes without finishing."
        return p.returncode, job.result()[0].decode(errors="replace").strip()
    finally:
        if p.returncode is None: p.kill()
def boards(): return {d.name: d for d in sorted((ROOT/"boards").glob("*")) if (d/"result.json").exists()}
def find(name):
    b = boards()
    if name not in b: raise ToolError(f"No board called {name!r}. Available: {', '.join(b) or 'none yet'}")
    d = b[name]; return d, next(d.glob("*.kicad_pcb"))

@mcp.tool()
async def kicad_status() -> str:
    """Says whether KiCad is ready to show boards live."""
    return await asyncio.to_thread(viewer.status)
@mcp.tool()
async def make_board(request: str, ctx: Context, watch: bool = True) -> str:
    """Makes a buck converter board from a request such as "12 V in, 3.3 V out, 2 A" and checks it with outside tools. Takes about a minute. With watch on, KiCad shows it being built."""
    async with BUSY:
        code, out = await run(ctx, 70, "make_board.py", " "+request.strip().lstrip("-"), *(["--watch"] if watch else []))
    m = re.search(r"^Files: (.+)$", out, re.M)
    return out+(f"\nBoard name: {pathlib.Path(m[1]).name}\nSimulation only. Not reviewed by an engineer; do not order it." if m else "")
@mcp.tool()
async def watch_board(name: str, ctx: Context, seconds: float = 12) -> str:
    """Replays a board that was already made, in KiCad: parts, then tracks, then the ground layer."""
    _, f = find(name)
    async with BUSY: return (await run(ctx, seconds+5, "kicad_live/viewer.py", f, max(3., min(60., seconds))))[1]
@mcp.tool()
async def list_boards() -> str:
    """Lists the boards made so far and whether each one works in simulation."""
    return "\n".join(f"{n}: {'works in simulation' if json.loads((d/'result.json').read_text())['works'] else 'does not pass'}" for n, d in boards().items()) or "No boards yet."
@mcp.tool()
async def check_board(name: str, ctx: Context) -> str:
    """Runs the outside checks (KiCad, FastHenry, ngspice) again on a board that was already made."""
    d, f = find(name); q = json.loads((d/"result.json").read_text())["asked"]
    async with BUSY: return (await run(ctx, 60, "verify/verify.py", f, q["load_A"], q["input_V"], q["output_V"]))[1]
if __name__ == "__main__": mcp.run()
