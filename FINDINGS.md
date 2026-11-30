# Findings: CopilotKit docs, Claude Agent SDK (Python) + React Native

Open doc defects for https://docs.copilotkit.ai/react-native/claude-sdk-python, found by following each page verbatim in this harness (Android emulator; iOS is not testable on Windows). Statuses are from reading today's pages and the harness code; the CI probe has not run on them yet (`"probed": false` in `assignment.json`).

Stack: `@copilotkit/react-native` 1.90.2, `@copilotkit/runtime` 1.90.2, `@ag-ui/client` 1.0.5, React Native 0.88.1 (React Native CLI), React 19.3.0, Expo 58.0.26 (Expo modules), `react-native-streamdown` 0.3.0, `react-native-worklets` 0.14.0, `react-native-reanimated` 4.8.0, `@babel/core` 7.29.13 / `@babel/traverse` 7.29.14 (pinned, see #7) · `claude-agent-sdk` 0.2.170, `ag-ui-claude-sdk` 0.2.4, `anthropic` 2.10.0, `ag-ui-protocol` 1.0.0, FastAPI 0.165.0 · Node 26.7.0, npm 12, Python 3.13 · Android emulator API 36 (x86_64) · Microsoft Windows 11 Pro · docs snapshot 2026-12-01.

## Dev blockers

### [Quickstart](https://docs.copilotkit.ai/react-native/claude-sdk-python)

**#1** The quickstart in the Claude Agent SDK (Python) section never connects a Claude agent. Its only runtime registers CopilotKit's built-in OpenAI agent; there is no install step for `ag-ui-claude-sdk` / `claude-agent-sdk`, no Python server and no runtime registration.
- **Doc:** `default: new BuiltInAgent({ model: "openai:gpt-6-luna", prompt: "You are a helpful assistant for a React Native app." })` in `server.ts`; the prerequisites ask for "An OpenAI API key".
- **Result:** following the page gives a chat on the built-in OpenAI agent, never on Claude. Every guide page needs a Claude agent served over AG-UI and registered in the runtime, which the reader has to work out alone.
- **Confirmed by harness:** the guide pages run on `HttpAgent` entries in `MyCopilotApp/runtime/pages-server.ts` (`ADDED:`) and the `ClaudeAgentAdapter` server `backend/agent_server.py` (`ADDED:`, built from the Claude Agent SDK quickstart's `main.py` in the non-React-Native section).

### [Tool Call Rendering](https://docs.copilotkit.ai/react-native/claude-sdk-python/generative-ui/tool-rendering)

**#2** The agent is two excerpts of an adapter whose helpers are never defined.
- **Doc:** `run_with_claude_agent_sdk(...)` / `_make_sdk_tool(...)` excerpts, e.g. `"model": _normalize_claude_agent_sdk_model(model),`, plus `weather_tool.py`.
- **Error:** as published the module fails with `NameError`: `_normalize_claude_agent_sdk_model`, `_build_sdk_tools`, `_set_state`, `_with_initial_state`, `ExecuteTool`, `COPILOTKIT_MCP_SERVER_NAME`, `COPILOTKIT_TOOL_PREFIX` and the imports are undefined, and nothing ties `get_weather` into `execute_tool`.
- **Confirmed by harness:** `backend/agents/tool_rendering.py` fills every missing piece (`ADDED:`) so the weather card can be tried.

### [State Rendering](https://docs.copilotkit.ai/react-native/claude-sdk-python/generative-ui/state-rendering)

**#3** The agent and the frontend use different state. `ResearchProgress` reads `status` / `draft` / `completed` / `total` from `useAgent({ agentId: "researcher" })`; the agent shown (`shared_state_read_write_agent.py`) writes `preferences` / `notes`, and its runner `run_shared_state_read_write_agent` is never shown. No runtime registers a `researcher` agent.
- **Result:** nothing the agent does can update the panel; it stays at its idle state.
- **Confirmed by harness:** `backend/agents/state_rendering.py` (loop, helpers, imports, `ADDED:`) and `researcher` registered in `MyCopilotApp/runtime/pages-server.ts`.

### [Shared State](https://docs.copilotkit.ai/react-native/claude-sdk-python/shared-state)

**#4** The agent is three fragments of a Messages API loop the page never shows.
- **Doc:** `async for chunk in run_shared_state_read_write_agent(input_data):` in `agent_server.py`; excerpts using `client.messages.stream(...)`, `normalize_claude_model`, `DEFAULT_ANTHROPIC_MODEL`; the callout says the route "intentionally uses its own Messages API loop".
- **Error:** `NameError` on `run_shared_state_read_write_agent`, `normalize_claude_model`, `DEFAULT_ANTHROPIC_MODEL`, `client`, `messages`, `system`, `tool_calls`, `msg_id`; no imports and no install step.
- **Confirmed by harness:** the loop is written in `backend/agents/shared_state.py` and `backend/agents/_messages_loop.py` (`ADDED:`).

### [State Streaming](https://docs.copilotkit.ai/react-native/claude-sdk-python/shared-state/streaming)

**#5** The agent code is one branch of a handler the page never shows.
- **Doc:** "This branch runs inside the streamed tool-argument handler." then `if current_tool_name == "write_document":`; a separate `stream_document_state` helper.
- **Result:** no handler, loop, prompt or tool registration for `write_document`, and two overlapping versions of the logic with no word on which to call.
- **Confirmed by harness:** `run_state_streaming` in `backend/agents/state_streaming.py` (`ADDED:`).

### [Sub-agents](https://docs.copilotkit.ai/react-native/claude-sdk-python/multi-agent/subagents)

**#6** No React Native frontend for the delegation log, and no supervisor loop.
- **Doc:** "On the frontend, the delegation log is a reactive render of the `delegations` slot." (no snippet follows); `_delegation_tool_schema`, `SUPERVISOR_TOOLS`, `_invoke_sub_agent` excerpts.
- **Result:** the loop that calls the supervisor and writes `delegations` is never shown; `normalize_claude_model`, `DEFAULT_ANTHROPIC_MODEL` and env `ANTHROPIC_SUBAGENT_MODEL` are undefined.
- **Confirmed by harness:** `run_subagents_agent` in `backend/agents/subagents.py` and `MyCopilotApp/pages/subagents/src/DelegationLog.tsx` (`ADDED:`).

## Minor notes

- **#7** A fresh install today resolves `@babel/core` / `@babel/traverse` 7.29.16, which makes every reply rendered with `@copilotkit/react-native/components` crash (`[Worklets] Tried to synchronously call a Remote Function`, from `remend`). Pinned in the app to 7.29.13 / 7.29.14.
- **#8** Guide pages set `runtimeUrl = "http://localhost:8200/api/copilotkit"`; on the Android emulator `localhost` is the device (the comment points to the quickstart's `10.0.2.2`).
- **#9** Prebuilt Components / Markdown: the `/components` chat needs `@gorhom/bottom-sheet`, `react-native-gesture-handler`, `react-native-reanimated`, `react-native-streamdown` (+ `react-native-worklets`, `react-native-enriched-markdown`, `remend`); the page lists them but gives no install command, and the worklets Bundle Mode setup is only in that library's guide.
- **#10** Multimodal Attachments: the message list is left as a placeholder (`{/* Your message list goes here. */}`), and the install step is Expo-only (`npx expo install ...`) on a bare CLI app.
- **#11** Frontend Tools / Components as Tools: the agent step is only `_build_frontend_tools(input_data: RunAgentInput)` with no imports, loop or server; the prose says `ClaudeAgentAdapter` needs no conversion but never shows it. Nothing tells Claude to call `render_bar_chart`.
- **#12** Agent Read-Only Context: the `agent.py` excerpt reads `input_data` and appends the context to `system`, both from a function the page never shows.
- **#13** HITL Overview: no backend shown, and the first snippet is a web `page.tsx` excerpt (`agentId: "hitl-in-chat"`, `book_call`, undefined `TimePickerCard`) that doesn't match the React Native `schedule_meeting` code.
- **#14** Pausing the Agent for Input: the backend is only `SYSTEM_PROMPT = dedent(...)`, with `dedent` not imported and no agent that uses the prompt.
- **#15** Headless Interrupts: `./src/ChatScreen` is imported but never shown (the quickstart's is used).
- **#16** Governed Action Approval UI: the interrupt agent example is LangGraph only (`from langgraph.types import interrupt`, `deliver_email` undefined); the page is run with its `useHumanInTheLoop` path.
- **#17** Programmatic Control: "Wrap Claude Agent SDK once to expose that endpoint" shows no code; the subscribe excerpt uses an undefined `setStatus`, and nothing renders `request`.
- **#18** Prebuilt Components, Markdown, Headless UI, Multimodal Attachments, Render agent state and Governed Actions show no agent: they run on the quickstart's runtime (`localhost:8200`, its built-in OpenAI agent), so a Claude agent is never involved (see #1). Headless Interrupts and Programmatic Control also show none and run on the `ClaudeAgentAdapter` from the Claude Agent SDK quickstart's `main.py`.

## Build-only

- **#19** WebMCP: the snippet calls `searchOrders(status)`, never defined (TS2304). The page itself says WebMCP is a no-op on React Native.
