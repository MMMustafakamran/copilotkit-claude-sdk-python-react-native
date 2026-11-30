# ADDED: one agent server for every guide page (port 8343). No React Native page shows how to serve its
# Claude Agent SDK agent; each page's agent (backend/agents/<page>.py) is mounted at /<page-id>.
# ClaudeAgentAdapter routes use the handler of the Claude Agent SDK quickstart's main.py
# (docs.copilotkit.ai/claude-sdk-python/quickstart, "Use an existing agent": RunAgentInput -> EventEncoder SSE);
# the Messages API loops stream their own encoded events. The per-page Copilot Runtime
# (MyCopilotApp/runtime/pages-server.ts, 8342) reaches each route with an HttpAgent.
# Run: uv run --env-file .env uvicorn agent_server:app --port 8343
import logging
from collections.abc import AsyncIterator, Callable

from ag_ui.core import EventType, RunAgentInput, RunErrorEvent
from ag_ui.encoder import EventEncoder
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

load_dotenv()

from agents import (  # noqa: E402
    frontend_tools,
    governed_actions,
    headless_ui,
    hitl,
    hitl_headless,
    markdown,
    multimodal_attachments,
    prebuilt_components,
    programmatic_control,
    shared_state_rendering,
    state_rendering,
    tool_rendering,
    use_interrupt,
)
from agents.agent_readonly import run_agent_readonly  # noqa: E402
from agents.shared_state import run_shared_state_read_write_agent  # noqa: E402
from agents.state_streaming import run_state_streaming  # noqa: E402
from agents.subagents import run_subagents_agent  # noqa: E402

app = FastAPI(title="Claude Agent SDK agents (React Native guide pages)")
logger = logging.getLogger("claude_agent")
SSE_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


# --- verbatim from docs.copilotkit.ai/react-native/claude-sdk-python/shared-state (agent_server.py) ---
@app.post("/shared-state-read-write")
async def shared_state_read_write_endpoint(request: Request) -> StreamingResponse:
    """Bidirectional shared state demo — UI writes preferences, agent writes notes.

    Uses its own streaming loop (not the shared sales-assistant
    ``run_agent``) because the state schema, tools, and prompt-injection
    middleware are all demo-specific.
    """
    body = await request.json()
    input_data = RunAgentInput(**body)

    async def event_stream() -> AsyncIterator[str]:
        async for chunk in run_shared_state_read_write_agent(input_data):
            yield chunk

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
# --- end verbatim ---


def _adapter_stream(adapter) -> Callable[[RunAgentInput], AsyncIterator[str]]:
    # Same body as the quickstart main.py run_agent.
    async def run(input_data: RunAgentInput) -> AsyncIterator[str]:
        encoder = EventEncoder()
        async for event in adapter.run(input_data):
            yield encoder.encode(event)

    return run


def _mount(path: str, stream: Callable[[RunAgentInput], AsyncIterator[str]]) -> None:
    @app.post(path)
    async def run_agent(input_data: RunAgentInput) -> StreamingResponse:
        encoder = EventEncoder()

        async def event_stream() -> AsyncIterator[str]:
            try:
                async for chunk in stream(input_data):
                    yield chunk
            except Exception as error:
                # Agent and streaming failures become a graceful RUN_ERROR (quickstart main.py).
                logger.exception("Claude agent run failed (%s)", path)
                yield encoder.encode(RunErrorEvent(type=EventType.RUN_ERROR, message=str(error)))

        return StreamingResponse(event_stream(), media_type="text/event-stream", headers=SSE_HEADERS)


# Pages that show no agent: the quickstart main.py adapter (agents/<page>.py).
_mount("/prebuilt-components", _adapter_stream(prebuilt_components.adapter))
_mount("/markdown", _adapter_stream(markdown.adapter))
_mount("/headless-ui", _adapter_stream(headless_ui.adapter))
_mount("/multimodal", _adapter_stream(multimodal_attachments.adapter))
_mount("/rendering-in-app", _adapter_stream(shared_state_rendering.adapter))
_mount("/programmatic-control", _adapter_stream(programmatic_control.adapter))
_mount("/governed-actions", _adapter_stream(governed_actions.adapter))
_mount("/hitl-headless", _adapter_stream(hitl_headless.adapter))
# Pages whose agent step is a prompt or a helper on top of that adapter.
_mount("/frontend-tools", _adapter_stream(frontend_tools.adapter))
_mount("/tool-based", _adapter_stream(frontend_tools.adapter))  # same agent.py excerpt as Frontend Tools
_mount("/human-in-the-loop", _adapter_stream(hitl.adapter))
_mount("/use-interrupt", _adapter_stream(use_interrupt.adapter))
# Pages with their own loop.
_mount("/tool-rendering", tool_rendering.stream)
_mount("/agent-readonly", run_agent_readonly)
_mount("/state-streaming", run_state_streaming)
_mount("/subagents", run_subagents_agent)
# State Rendering: the page's own agent_server.py endpoint (APIRouter in agents/state_rendering.py).
app.include_router(state_rendering.app, prefix="/state-rendering")
