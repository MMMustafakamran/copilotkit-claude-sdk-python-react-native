// ADDED: Copilot Runtime for the guide pages (port 8342). No React Native page wires a Claude Agent SDK
// agent into the runtime; the wiring is the Backend section's "Connect AG-UI agents" (HttpAgent pointing
// at the agent server). One runtime per page, mounted at /<page-id>/api/copilotkit, each with the page's
// agent as `default` (the id the page's chat uses), plus `researcher` on State Rendering (its chat uses
// agentName="researcher"). Built like the quickstart's server.ts (createCopilotNodeListener, cors: true).
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { HttpAgent } from "@ag-ui/client";
import { CopilotRuntime } from "@copilotkit/runtime/v2";
import { createCopilotNodeListener } from "@copilotkit/runtime/v2/node";

const AGENT_SERVER = process.env.AGENT_SERVER_URL ?? "http://localhost:8343";
const PAGES: Record<string, { path: string; ids?: string[] }> = {
  "prebuilt-components": { path: "/prebuilt-components" },
  markdown: { path: "/markdown" },
  "headless-ui": { path: "/headless-ui" },
  multimodal: { path: "/multimodal" },
  "frontend-tools": { path: "/frontend-tools" },
  "tool-based": { path: "/tool-based" },
  "tool-rendering": { path: "/tool-rendering" },
  // State Rendering: the page's agent_server.py endpoint (shared_state_read_write_agent.py)
  "state-rendering": { path: "/state-rendering/shared-state-read-write", ids: ["default", "researcher"] },
  "shared-state": { path: "/shared-state-read-write" },
  "rendering-in-app": { path: "/rendering-in-app" },
  "state-streaming": { path: "/state-streaming" },
  "agent-readonly": { path: "/agent-readonly" },
  "human-in-the-loop": { path: "/human-in-the-loop" },
  "use-interrupt": { path: "/use-interrupt" },
  "hitl-headless": { path: "/hitl-headless" },
  "governed-actions": { path: "/governed-actions" },
  subagents: { path: "/subagents" },
  "programmatic-control": { path: "/programmatic-control" },
};

type Listener = (req: IncomingMessage, res: ServerResponse) => unknown;
const listeners: [string, Listener][] = Object.entries(PAGES).map(([page, { path, ids }]) => {
  const agents = Object.fromEntries((ids ?? ["default"]).map((id) => [id, new HttpAgent({ url: `${AGENT_SERVER}${path}` })]));
  const runtime = new CopilotRuntime({ agents });
  return [`/${page}/`, createCopilotNodeListener({ runtime, basePath: `/${page}/api/copilotkit`, cors: true }) as Listener];
});

const port = Number(process.env.PORT ?? 8342);
createServer((req, res) => {
  const hit = listeners.find(([prefix]) => (req.url ?? "").startsWith(prefix));
  if (hit) return hit[1](req, res);
  res.writeHead(req.url === "/" ? 200 : 404, { "content-type": "text/plain" });
  res.end(req.url === "/" ? "page runtimes: " + Object.keys(PAGES).join(", ") : "not found");
}).listen(port, () => console.log(`page runtimes listening at http://localhost:${port}/<page>/api/copilotkit`));
