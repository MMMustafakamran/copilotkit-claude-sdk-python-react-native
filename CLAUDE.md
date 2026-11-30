# Claude Agent SDK (Python) + react-native harness

<!-- GENERATED from registry.json by 2-shared/qa-kit/registry.py. Do not edit: change the registry entry. -->

Docs QA harness for CopilotKit + Claude Agent SDK (Python) (react-native): https://docs.copilotkit.ai/react-native/claude-sdk-python. One route per doc page, doc code verbatim, one clip per working page. The goal is to find doc defects; fixes that hide one are banned.

## Rules

`.qa/` is the vendored copy of the shared tooling and rules (written by the sync script; never edit it here). Only the core is always loaded; open the pack for the job at hand.

@.qa/rules/CORE.md

- Building or changing a page, probing, findings: [.qa/rules/packs/build.md](.qa/rules/packs/build.md)
- Recorder actions and clips: [.qa/rules/packs/clip.md](.qa/rules/packs/clip.md)
- Doc drift and versions: [.qa/rules/packs/drift.md](.qa/rules/packs/drift.md)

Every clip is watched by a person before it is uploaded. Never review, score or summarise a recorded clip, and never build anything that does.

## This harness

- Ports (never 3000 / 8000):
  - **8340**: Metro (React Native dev server); the debug app reaches it at 10.0.2.2:8340
  - **8341**: quickstart Copilot Runtime (MyCopilotApp/server.ts, built-in agent)
  - **8342**: page runtimes (MyCopilotApp/runtime/pages-server.ts), one per guide page, each with its Claude agent
  - **8343**: Python agent server (backend/agent_server.py), every guide page's Claude Agent SDK agent
  - **8349**: device mirror (autorecorder/actions/android-mirror.ts, started by the recorder): the emulator screen as the demo window
- Keys: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`. Names in `.env.example`; values in gitignored env files locally and GitHub secrets in CI. Never print or commit them.
- No Anthropic key in CI: the Claude Agent SDK runs only on Anthropic models, so agent pages fail until an ANTHROPIC_API_KEY secret is added; not filmed until then.
- The app is `MyCopilotApp/` (React Native CLI, Android). Each doc page is a screen in `MyCopilotApp/pages/<id>/`, opened with the deep link `copilotqa://page/<id>` (harness router `MyCopilotApp/App.tsx`).
- The recorder films the doc and the code in Chromium and the demo on the Android emulator: `autorecorder/actions/android-mirror.ts` (started by `npm run record`) shows the screen in the demo window and `autorecorder/actions/android.actions.ts` drives the app over adb.
- Probe on the emulator with `cd autorecorder && npm run probe -- <ids>` (tools/probe-android.mts; prompts and steps in tools/probe-prompts.json). One emulator runs one page at a time.
- Build the debug APK with `bash tools/build-apk.sh` (on Windows it builds from a mirror in a short folder, `QA_BUILD_DIR`: the native build hits the 260-character path limit, and a `subst` drive breaks codegen).
- The doc's runtime port 8200 is overridden with its own `PORT`; guide pages' `localhost:8200` runtime URLs are `CHANGED:` to `10.0.2.2:<harness port>`.
- Env files: backend/.env (ANTHROPIC_API_KEY, the guide pages' Claude agents) and MyCopilotApp/.env (OPENAI_API_KEY, the quickstart's built-in agent).
- Every model is claude-haiku-5-5 while building (CHANGED: tags); the doc uses claude-opus-4-8.
- Start everything: `bash start-all.sh`. Recorder: `autorecorder/` (`npm run record -- --pages=<id>`, `doctor`); `autorecorder/core/` is generated, never edited here.
- `assignment.json` is the single record per page: status, findings, and for a working page its clip.

## Working from this repo alone

The rules mention files of the pipeline workspace (`registry.json`, `2-shared/qa-kit/sync.sh`, `registry.py`, `3-output/`). Without that workspace:
- Shared tools are in `.qa/`: `python .qa/pages/deliver.py`, `node .qa/tools/drift.mjs`, `npx tsx ../.qa/tools/probe.mts` (from `autorecorder/`).
- Put downloaded CI runs and approved clips in `out/<YYYY-MM-DD>/runs/` and `out/<YYYY-MM-DD>/deliver/` (gitignored), in place of `3-output/<date>/`.
- Ports, CI settings, the rules and `autorecorder/core/` are set in the pipeline workspace: never edit them here; ask the owner.
