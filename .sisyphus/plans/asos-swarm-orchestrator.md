# Autonomous Swarm Orchestrator Sandbox (ASOS)

## TL;DR

> **Quick Summary**: Build a hierarchical AI command sandbox that translates operator text intent into coordinated behavior across 20–200 autonomous simulation assets, with a Redpanda event backbone, deterministic replay, and a full explainability layer powered by the GitHub Copilot SDK.
>
> **Deliverables**:
> - Monorepo: pnpm + Turborepo (TS) + Docker Compose (Python services + Redpanda)
> - React + MapLibre tactical operations UI (mission planning, live theater, roster, replay, explainability)
> - FastAPI simulation engine: 2D world, 50 assets, behavior state machines, sensor/battery/comms models
> - FastAPI orchestrator: mission decomposition, team leaders, fleet constraints, replan triggers
> - FastAPI Copilot intent service: text → structured mission plan via `github-copilot-sdk`
> - Redpanda event backbone: 5 topics, event-sourced mission log, deterministic replay
> - SQLite (entities) + DuckDB (replay analytics) dual-store
> - Contested environment: signal degradation zones, packet loss, GPS drift, autonomous fallback
> - Replay engine: deterministic playback from DuckDB event log, variable speed
> - Metrics dashboard: mission KPIs, asset survival, comms quality over time
>
> **Estimated Effort**: XL (8 phases, ~35 tasks)
> **Parallel Execution**: YES — phases are sequential gates; within each phase tasks parallelize
> **Critical Path**: Phase 1 infra → Phase 2 data model → Phase 3 sim loop → Phase 4 hierarchy → Phase 5 orchestrator → Phase 6 Copilot → Phase 7 contested → Phase 8 replay

---

## Context

### Original Request
Build an Autonomous Swarm Orchestrator Sandbox — a simulation research platform for studying hierarchical swarm coordination. Operator issues high-level intent; orchestration layer decomposes it; team leaders coordinate sectors/roles; asset agents execute locally with graceful fallback under contested conditions. Kafka-style event backbone explicitly requested. Matches DIU Autonomous Vehicle Orchestrator challenge framing.

### Interview Summary
- **Plan scope**: All 8 phases in one plan
- **Event backbone**: Redpanda from day 1 (Kafka-compatible, single binary)
- **LLM integration**: GitHub Copilot SDK (`pip install github-copilot-sdk`, Python)
- **Storage**: SQLite for entities + DuckDB for analytics/replay
- **Test strategy**: Tests after implementation + agent-executed QA scenarios for all tasks
- **Dev environment**: pnpm + Turborepo + Docker Compose
- **Frontend**: React + TypeScript + MapLibre GL + Zustand + TanStack Table
- **Backend**: FastAPI (Python 3.12) across all services

### Metis Review — Key Findings
1. **Copilot CLI in Docker**: Use mock-first architecture — `LLMProvider` interface, `MockLLMProvider` built first, `CopilotLLMProvider` wired in Phase 6. Copilot CLI runs on host dev machine in server mode.
2. **WebSocket strategy**: FastAPI WebSocket bridge (not direct Redpanda HTTP Proxy) — simpler, single mux'd connection per client.
3. **Sim tick rate**: 1 Hz for MVP (1 tick/second). Sufficient for 50 assets, manageable Redpanda throughput.
4. **Event sourcing depth**: Event-driven with snapshots — events flow through Redpanda, mutable entity state in SQLite, DuckDB for event log replay.
5. **Redpanda cold start**: `depends_on: condition: service_healthy` with proper health checks.
6. **DuckDB concurrent access**: Only sim-engine writes DuckDB. Replay/metrics reads only.
7. **Content filter risk**: Use neutral terminology throughout (asset, exclusion zone, signal degradation area).

---

## Work Objectives

### Core Objective
Deliver a fully functional swarm coordination research sandbox where a single operator can issue text intent, observe live asset execution on a 2D map, inspect team-level decisions, simulate contested conditions, and replay any mission with full explainability.

### Concrete Deliverables
- `apps/web` — React SPA with 8 operator panels
- `services/sim-engine` — World simulator + asset runtime
- `services/orchestrator` — Mission planner + team hierarchy
- `services/copilot-intent` — LLM intent parser + explanation generator
- `packages/shared-types` — Zod + Pydantic event schemas
- `docker-compose.yml` — Full stack: Redpanda, Console, all services, hot-reload
- SQLite DB with 14 entity types + DuckDB replay store
- 5 Redpanda topics with defined partition strategy
- Deterministic replay from seed + event log

### Definition of Done
- [ ] `docker compose up -d` → all 5 services healthy within 30s
- [ ] Operator types mission text → structured plan returned within 5s
- [ ] 30 assets execute mission → visible on map with live telemetry
- [ ] Inject signal degradation → assets fall back autonomously (visible in explainability panel)
- [ ] Replay past mission → identical outcome from same seed
- [ ] Operator overrides assignment → confirmed in event log

### Must Have
- Redpanda event backbone running from Phase 1, all domain events flowing through it
- `LLMProvider` interface with `MockLLMProvider` implemented before `CopilotLLMProvider`
- Deterministic simulation (seeded random) from day 1
- All 14 entity types defined in shared schema before any service implements them
- Single mux'd WebSocket connection per browser client
- Asset agents use state machine (idle → transit → execute → return → fallback)
- Every service has `/health` endpoint

### Must NOT Have (Guardrails)
- No 3D visualization, voice input, or Monte Carlo in any phase
- No real pathfinding (A*, RRT) — simple waypoint/grid movement only
- No real physics — 2D grid movement, linear interpolation
- No custom behavior tree engine — simple Python state machines only
- No real encryption/COMSEC — comms quality is a float 0.0–1.0
- No multi-user auth — single operator session
- No 200+ drone optimization in MVP — design for scale, implement for 50
- No real ML/learned policies — rule-based or LLM-prompted only
- No more than 3 asset classes in MVP (scout, relay, observer)
- No custom map tile server — use free providers with MapLibre
- No direct Redpanda HTTP Proxy on frontend — all via FastAPI WebSocket bridge
- Services communicate ONLY via Redpanda events and REST APIs (no direct imports)
- No UI component before its backing API exists

---

## Verification Strategy

> **ZERO HUMAN INTERVENTION** — ALL verification is agent-executed. No exceptions.

### Test Decision
- **Infrastructure exists**: NO (empty repo)
- **Automated tests**: Tests after implementation (pytest for Python, vitest for TS)
- **Framework**: pytest + httpx (Python), vitest + @testing-library/react (TS)
- **Pattern**: Each phase ends with a verification task that runs automated checks

### QA Policy
Every task includes agent-executed QA scenarios. Evidence saved to `.sisyphus/evidence/task-{N}-{slug}.{ext}`.

- **Backend API**: Bash (`curl`) — send requests, assert status + response fields
- **Frontend/UI**: Playwright — navigate, interact, assert DOM, screenshot
- **Sim/events**: Bash (`websocat`, `rpk`) — consume topics, assert event structure
- **Full-stack**: Bash + Playwright combined

---

## Execution Strategy

### Phase Gates (Sequential)

> Phases are sequential gates — each phase must be verified before the next begins.
> Within each phase, tasks run in parallel.

```
Phase 1: Foundation + Infrastructure     (Tasks 1-7)   — Docker, Redpanda, scaffolding
Phase 2: Data Model + Schema             (Tasks 8-11)  — 14 entities, Pydantic, migrations
Phase 3: World Simulation Engine         (Tasks 12-17) — Sim loop, assets, sensors, WebSocket
Phase 4: Team Hierarchy                  (Tasks 18-21) — Team leaders, assignment, local replan
Phase 5: Commander Orchestrator          (Tasks 22-25) — Mission decomposition, fleet constraints
Phase 6: Copilot Intent Layer            (Tasks 26-29) — LLMProvider, SDK integration, explainability
Phase 7: Contested Environment           (Tasks 30-33) — Signal zones, packet loss, GPS drift, fallback
Phase 8: Replay + Metrics               (Tasks 34-38) — Event log, replay engine, dashboards
Final Verification Wave                  (F1-F4)       — Compliance, quality, QA, scope
```

### Parallel Groups Within Phases

```
Phase 1 (all parallel, infra setup):
├── T1: Monorepo scaffold (pnpm, turbo, .gitignore, .editorconfig)
├── T2: Docker Compose (Redpanda v26.1.1 + Console v3.7.0 + service stubs)
├── T3: Shared types package (Zod + Pydantic event schemas, 5 topics defined)
├── T4: sim-engine service scaffold (FastAPI, /health, Dockerfile)
├── T5: orchestrator service scaffold (FastAPI, /health, Dockerfile)
├── T6: copilot-intent service scaffold (FastAPI, /health, Dockerfile, LLMProvider interface)
└── T7: Web app scaffold (Vite + React + TS + MapLibre blank map)

Phase 2 (T8→T9 then T10→T11):
├── T8: SQLite schema + Alembic migrations (all 14 entities)
├── T9: Pydantic domain models + CRUD API endpoints (Mission, Team, Asset, Objective)
├── T10: DuckDB replay schema + writer module
└── T11: Seed data generator + validation script

Phase 3 (T12→T13 parallel, then T14→T15→T16 parallel, T17 after all):
├── T12: 2D theater model (grid, terrain cells, coordinate system)
├── T13: Sim tick loop (1Hz, seeded random, Redpanda telemetry producer)
├── T14: Asset agent state machine (idle/transit/execute/return/lost-link)
├── T15: Battery + comms quality model
├── T16: Sensor model (range, FOV, detection probability, contacts)
└── T17: WebSocket bridge + frontend live map rendering

Phase 4 (all parallel):
├── T18: Team leader entity + sector assignment logic
├── T19: Greedy allocation engine (capability-fit, battery-margin, proximity)
├── T20: Team-level local replan (loss recovery, task handoff)
└── T21: Team status API + frontend team command panel

Phase 5 (T22 first, then T23+T24 parallel, T25 after):
├── T22: Mission decomposition engine (objectives → phases → team tasks)
├── T23: Fleet constraint engine (battery reserve, no-fly zones, comms range)
├── T24: Commander decision loop (monitors events, triggers replan)
└── T25: Mission planning UI panel + constraint editor

Phase 6 (T26 first, then T27+T28 parallel, T29 after):
├── T26: LLMProvider interface + MockLLMProvider (canned responses)
├── T27: CopilotLLMProvider (github-copilot-sdk, gpt-5, define_tool pattern)
├── T28: Intent parsing flow (text → structured MissionPlan via Copilot tools)
└── T29: Explainability panel + mission Q&A side panel

Phase 7 (all parallel):
├── T30: Signal degradation zones (2D areas, comms/GPS quality reduction)
├── T31: Packet loss simulation (probabilistic Redpanda consumer drop)
├── T32: GPS position drift model (inside degradation areas)
└── T33: Autonomous fallback behaviors (RTB, loiter, last-known, disconnected-autonomy)

Phase 8 (T34 first, then T35+T36 parallel, T37+T38 after):
├── T34: Event log capture (all Redpanda events → DuckDB with timestamps)
├── T35: Replay engine (deterministic playback from event log, variable speed)
├── T36: Mission metrics engine (KPIs: coverage%, track-continuity, asset-survival)
├── T37: Replay UI (timeline scrubber, branch diff, synchronized map)
└── T38: Metrics dashboard + mission export (JSON/CSV log)
```

### Agent Dispatch Summary

- **Phase 1**: T1→`quick`, T2→`unspecified-high`, T3→`unspecified-high`, T4-T6→`quick`, T7→`visual-engineering`
- **Phase 2**: T8→`unspecified-high`, T9→`unspecified-high`, T10→`quick`, T11→`quick`
- **Phase 3**: T12→`unspecified-high`, T13→`unspecified-high`, T14→`deep`, T15→`quick`, T16→`unspecified-high`, T17→`visual-engineering`
- **Phase 4**: T18→`unspecified-high`, T19→`unspecified-high`, T20→`deep`, T21→`visual-engineering`
- **Phase 5**: T22→`deep`, T23→`unspecified-high`, T24→`deep`, T25→`visual-engineering`
- **Phase 6**: T26→`unspecified-high`, T27→`deep`, T28→`deep`, T29→`visual-engineering`
- **Phase 7**: T30→`unspecified-high`, T31→`unspecified-high`, T32→`quick`, T33→`deep`
- **Phase 8**: T34→`unspecified-high`, T35→`deep`, T36→`unspecified-high`, T37→`visual-engineering`, T38→`visual-engineering`
- **Final**: F1→`oracle`, F2→`unspecified-high`, F3→`unspecified-high`, F4→`deep`

---

## TODOs

### Phase 1 — Foundation + Infrastructure

- [ ] 1. Monorepo scaffold

  **What to do**:
  - Create `pnpm-workspace.yaml` referencing `apps/*`, `packages/*`, `services/*`
  - Create root `package.json` with `name: "asos"`, `private: true`, pnpm 9+, turbo dev/build scripts
  - Create `turbo.json` with pipeline: `build`, `dev`, `lint`, `test` — TS packages only; Python services wired via shell scripts
  - Create `.gitignore` covering: `node_modules/`, `dist/`, `__pycache__/`, `*.pyc`, `.env`, `*.db`, `*.duckdb`, `.sisyphus/evidence/`
  - Create `.editorconfig`: 2-space indent for TS/JSON/YAML, 4-space for Python, LF line endings
  - Create `README.md` with project overview, architecture diagram (ASCII), and `docker compose up` quickstart
  - Create `.env.example` with all required env vars: `REDPANDA_BROKERS`, `DATABASE_URL`, `DUCKDB_PATH`, `COPILOT_GITHUB_TOKEN`, `SIM_SEED`, `SIM_TICK_HZ`
  - Create `Makefile` with targets: `up`, `down`, `logs`, `test`, `lint`, `seed`

  **Must NOT do**:
  - Do not create any Python service code yet (T4–T6 handle that)
  - Do not create the React app yet (T7 handles that)
  - Do not add any domain logic

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T2, T3, T4, T5, T6, T7)
  - **Blocks**: All subsequent tasks (foundational structure)
  - **Blocked By**: None

  **References**:
  - pnpm workspaces docs: https://pnpm.io/workspaces
  - Turborepo multi-language: https://turbo.build/repo/docs/guides/tools/python

  **Acceptance Criteria**:
  - [ ] `pnpm install` runs without errors from repo root
  - [ ] `ls apps/ packages/ services/` shows all three directories
  - [ ] `.env.example` contains all 6 required vars
  - [ ] `cat pnpm-workspace.yaml` shows `apps/*`, `packages/*`, `services/*`

  **QA Scenarios**:
  ```
  Scenario: Monorepo structure valid
    Tool: Bash
    Steps:
      1. Run: pnpm install --frozen-lockfile
      2. Run: cat pnpm-workspace.yaml | grep "apps/\*"
      3. Run: cat turbo.json | python3 -c "import sys,json; d=json.load(sys.stdin); assert 'build' in d['tasks']"
    Expected Result: All commands exit 0
    Evidence: .sisyphus/evidence/task-1-monorepo-scaffold.txt
  ```

  **Commit**: YES (group with T2–T7 as Phase 1 commit)

---

- [ ] 2. Docker Compose — Redpanda + service stubs

  **What to do**:
  - Create `docker-compose.yml` with:
    - `redpanda-0`: `docker.redpanda.com/redpandadata/redpanda:v26.1.1` — `--mode dev-container --smp 1 --memory 512M` — ports 19092 (Kafka), 18081 (Schema Registry), 18082 (HTTP Proxy), 19644 (Admin), 9092 (internal)
    - `redpanda-console`: `docker.redpanda.com/redpandadata/console:v3.7.0` — port 8080 — `depends_on: redpanda-0: condition: service_healthy`
    - `sim-engine`: `build: services/sim-engine` — port 8000 — env from `.env` — `depends_on: redpanda-0: condition: service_healthy`
    - `orchestrator`: `build: services/orchestrator` — port 8001 — env from `.env` — `depends_on: redpanda-0: condition: service_healthy`
    - `copilot-intent`: `build: services/copilot-intent` — port 8002 — env from `.env` — `depends_on: redpanda-0: condition: service_healthy`
  - Add Redpanda health check: `rpk cluster health --api-urls http://redpanda-0:9644 | grep 'Healthy: true'`
  - Create `scripts/init-topics.sh`: bash script that uses `rpk topic create` to create all 5 topics with correct partition counts
    - `commands` — 4 partitions (partition key: mission_id)
    - `events` — 8 partitions (partition key: entity_id)
    - `telemetry` — 16 partitions (partition key: asset_id) — retention 1 hour
    - `alerts` — 1 partition (ordered)
    - `explanations` — 4 partitions (partition key: session_id)
  - Add `init-topics` service in docker-compose that runs `scripts/init-topics.sh` once on startup then exits
  - Add `volumes` for SQLite and DuckDB persistence

  **Must NOT do**:
  - Do not write actual Python service code (T4–T6 handle that)
  - Do not add more than 5 topics
  - Do not use Kafka (full Apache) — Redpanda only

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T3, T4, T5, T6, T7)
  - **Blocks**: All service tasks that need Redpanda running
  - **Blocked By**: None

  **References**:
  - Redpanda Docker Compose: https://docs.redpanda.com/current/deploy/deployment-option/self-hosted/docker-image/
  - rpk topic create: https://docs.redpanda.com/current/reference/rpk/rpk-topic/rpk-topic-create/

  **Acceptance Criteria**:
  - [ ] `docker compose up -d` exits 0
  - [ ] `docker compose ps` shows all 5 containers running (or `init-topics` exited 0)
  - [ ] `curl -sf http://localhost:8080` returns Redpanda Console HTML
  - [ ] `docker compose exec redpanda-0 rpk topic list` shows all 5 topics

  **QA Scenarios**:
  ```
  Scenario: Redpanda healthy and topics created
    Tool: Bash
    Steps:
      1. docker compose up -d
      2. sleep 20
      3. docker compose exec redpanda-0 rpk cluster health | grep "Healthy: true"
      4. docker compose exec redpanda-0 rpk topic list | grep -c "commands\|events\|telemetry\|alerts\|explanations" — expect 5
      5. curl -sf http://localhost:8080 — expect 200
    Expected Result: All commands exit 0, 5 topics present
    Evidence: .sisyphus/evidence/task-2-redpanda-health.txt

  Scenario: Service containers start
    Tool: Bash
    Steps:
      1. docker compose ps --format json | python3 -c "import sys,json; svcs=[json.loads(l) for l in sys.stdin]; assert all(s['State']=='running' for s in svcs if s['Service']!='init-topics')"
    Expected Result: All non-init services running
    Evidence: .sisyphus/evidence/task-2-containers-running.txt
  ```

  **Commit**: YES (group with Phase 1)

---

- [ ] 3. Shared types package — event schemas

  **What to do**:
  - Create `packages/shared-types/` as a pnpm package
  - Create `packages/shared-types/package.json`: name `@asos/shared-types`, exports `./dist/index.js`
  - Create `packages/shared-types/src/events/` with TypeScript + Zod schemas for all 5 Redpanda topics:
    - `commands.ts`: `MissionCommandEvent`, `OverrideCommandEvent`, `ConstraintUpdateEvent` (partitioned by `mission_id`)
    - `events.ts`: `MissionCreatedEvent`, `TeamAssignedEvent`, `AssetTaskedEvent`, `AssetLostEvent`, `ObjectiveCompletedEvent`, `ReplanTriggeredEvent` (partitioned by `entity_id`)
    - `telemetry.ts`: `AssetTelemetryEvent` — `{ asset_id, timestamp, position: {x,y}, battery: 0-1, comms_quality: 0-1, state, heading, speed, sensor_contacts: string[] }` (partitioned by `asset_id`)
    - `alerts.ts`: `AlertEvent` — `{ alert_id, severity, type, message, entity_id, timestamp }` (single partition)
    - `explanations.ts`: `ExplanationEvent` — `{ explanation_id, session_id, entity_id, entity_type, what, why, what_changed, what_next, confidence, timestamp }` (partitioned by `session_id`)
  - Create `packages/shared-types/src/domain/` with TypeScript types for all 14 domain entities (interfaces, not Zod — these are for type-checking only)
  - Create `packages/shared-types/src/index.ts` re-exporting everything
  - Mirror ALL event schemas as Python Pydantic models in `packages/shared-types/python/schemas.py` — exact field parity with TS definitions
  - Add `tsconfig.json` and `vite.config.ts` (library mode) for building

  **Must NOT do**:
  - Do not add business logic here — types only
  - Do not create React components
  - Do not deviate from the 5-topic, 14-entity structure

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T2, T4, T5, T6, T7)
  - **Blocks**: T8 (SQLite schema), T9 (Pydantic models), T13 (telemetry producer), T17 (WebSocket bridge)
  - **Blocked By**: None

  **References**:
  - Zod docs: https://zod.dev
  - Pydantic v2 docs: https://docs.pydantic.dev/latest/

  **Acceptance Criteria**:
  - [ ] `pnpm --filter @asos/shared-types build` exits 0
  - [ ] `dist/index.js` and `dist/index.d.ts` exist
  - [ ] All 5 topic schemas exported with Zod `.parse()` method
  - [ ] `python3 packages/shared-types/python/schemas.py` exits 0 (no import errors)
  - [ ] TypeScript and Python field names match exactly (verified by inspection)

  **QA Scenarios**:
  ```
  Scenario: Zod schemas parse valid telemetry event
    Tool: Bash
    Steps:
      1. pnpm --filter @asos/shared-types build
      2. node -e "const {AssetTelemetryEvent} = require('./packages/shared-types/dist/index.js'); AssetTelemetryEvent.parse({asset_id:'a1',timestamp:Date.now(),position:{x:5,y:3},battery:0.8,comms_quality:0.9,state:'transit',heading:45,speed:5,sensor_contacts:[]}); console.log('OK')"
    Expected Result: prints "OK"
    Evidence: .sisyphus/evidence/task-3-schema-parse.txt

  Scenario: Python schemas import cleanly
    Tool: Bash
    Steps:
      1. python3 -c "from packages.shared_types.python.schemas import AssetTelemetryEvent; e=AssetTelemetryEvent(asset_id='a1',timestamp=1,position={'x':5,'y':3},battery=0.8,comms_quality=0.9,state='transit',heading=45,speed=5,sensor_contacts=[]); print('OK')"
    Expected Result: prints "OK"
    Evidence: .sisyphus/evidence/task-3-python-schemas.txt
  ```

  **Commit**: YES (group with Phase 1)

---

- [ ] 4. sim-engine service scaffold

  **What to do**:
  - Create `services/sim-engine/` directory structure:
    ```
    services/sim-engine/
    ├── pyproject.toml      # Python 3.12, dependencies: fastapi, uvicorn, aiokafka, pydantic-settings, sqlalchemy, aiosqlite, duckdb
    ├── Dockerfile          # FROM python:3.12-slim, pip install, COPY src/, CMD uvicorn
    ├── package.json        # Thin wrapper: name "@asos/sim-engine", scripts: dev/build/test
    ├── src/
    │   ├── __init__.py
    │   ├── main.py         # FastAPI app factory, lifespan context manager
    │   ├── config.py       # Pydantic Settings: REDPANDA_BROKERS, DATABASE_URL, DUCKDB_PATH, SIM_SEED, SIM_TICK_HZ
    │   └── api/
    │       ├── __init__.py
    │       └── health.py   # GET /health → {status: "ok", service: "sim-engine", version: "0.1.0"}
    └── tests/
        ├── __init__.py
        └── test_health.py  # pytest: assert GET /health returns 200 with correct body
    ```
  - `main.py` must use `asynccontextmanager` lifespan (not deprecated `on_event`)
  - `config.py` must use `pydantic_settings.BaseSettings` with env file support
  - `Dockerfile` must produce a working container: `docker build services/sim-engine -t asos-sim-engine && docker run --rm asos-sim-engine python -c "import src.main"` succeeds

  **Must NOT do**:
  - Do not add simulation logic yet (T12–T16 handle that)
  - Do not add Redpanda producer/consumer yet (T13 handles that)
  - Do not add SQLite tables yet (T8 handles that)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T2, T3, T5, T6, T7)
  - **Blocks**: T8, T12, T13, T14, T15, T16, T17
  - **Blocked By**: None

  **References**:
  - FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
  - Pydantic Settings: https://docs.pydantic.dev/latest/concepts/pydantic_settings/
  - aiokafka: https://aiokafka.readthedocs.io/

  **Acceptance Criteria**:
  - [ ] `docker compose up sim-engine` → container starts, stays running
  - [ ] `curl -sf http://localhost:8000/health` returns `{"status":"ok","service":"sim-engine"}`
  - [ ] `cd services/sim-engine && python -m pytest tests/ -v` passes

  **QA Scenarios**:
  ```
  Scenario: Health endpoint responds correctly
    Tool: Bash
    Steps:
      1. docker compose up -d sim-engine
      2. sleep 5
      3. curl -sf http://localhost:8000/health | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['status']=='ok' and d['service']=='sim-engine'"
    Expected Result: Health check passes
    Evidence: .sisyphus/evidence/task-4-sim-health.txt
  ```

  **Commit**: YES (group with Phase 1)

---

- [ ] 5. orchestrator service scaffold

  **What to do**:
  - Mirror the same structure as T4 for `services/orchestrator/`:
    ```
    services/orchestrator/
    ├── pyproject.toml      # fastapi, uvicorn, aiokafka, pydantic-settings, sqlalchemy, aiosqlite
    ├── Dockerfile
    ├── package.json        # name "@asos/orchestrator"
    ├── src/
    │   ├── main.py
    │   ├── config.py
    │   └── api/
    │       └── health.py   # GET /health → {status:"ok", service:"orchestrator"}
    └── tests/
        └── test_health.py
    ```
  - Port 8001 (not 8000)
  - Same lifespan, same settings pattern as sim-engine

  **Must NOT do**:
  - No mission planning logic yet (T22 handles that)
  - No team hierarchy logic yet (T18–T20 handle that)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T2, T3, T4, T6, T7)
  - **Blocks**: T18, T19, T20, T21, T22, T23, T24, T25
  - **Blocked By**: None

  **References**:
  - Pattern reference: `services/sim-engine/` (T4 output) — follow exact same structure

  **Acceptance Criteria**:
  - [ ] `curl -sf http://localhost:8001/health` returns `{"status":"ok","service":"orchestrator"}`
  - [ ] pytest passes in `services/orchestrator/tests/`

  **QA Scenarios**:
  ```
  Scenario: Health endpoint
    Tool: Bash
    Steps:
      1. docker compose up -d orchestrator && sleep 5
      2. curl -sf http://localhost:8001/health | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['service']=='orchestrator'"
    Expected Result: correct service name returned
    Evidence: .sisyphus/evidence/task-5-orchestrator-health.txt
  ```

  **Commit**: YES (group with Phase 1)

---

- [ ] 6. copilot-intent service scaffold + LLMProvider interface

  **What to do**:
  - Create `services/copilot-intent/` with same scaffold pattern as T4/T5 (port 8002)
  - Add `github-copilot-sdk` to `pyproject.toml` dependencies (Python 3.12+)
  - Create `src/llm/provider.py` — abstract `LLMProvider` base class with these abstract methods:
    ```python
    class LLMProvider(ABC):
        @abstractmethod
        async def parse_intent(self, text: str, fleet_state: dict) -> MissionPlan: ...
        @abstractmethod
        async def generate_explanation(self, event: dict, context: dict) -> ExplanationEvent: ...
        @abstractmethod
        async def answer_question(self, question: str, mission_state: dict) -> str: ...
        @abstractmethod
        async def summarize_after_action(self, mission_log: dict) -> str: ...
    ```
  - Create `src/llm/mock_provider.py` — `MockLLMProvider(LLMProvider)` that returns canned responses:
    - `parse_intent` returns a hardcoded `MissionPlan` with 2 objectives, 1 constraint
    - `generate_explanation` returns a canned `ExplanationEvent` with realistic text
    - `answer_question` returns `"Mock answer: mission is ongoing"`
    - `summarize_after_action` returns `"Mock summary: mission completed"`
  - Wire `MockLLMProvider` as the default provider in app startup (NOT `CopilotLLMProvider` — that comes in T27)
  - Create `src/api/intent.py` — `POST /api/v1/intent/parse` endpoint that calls `provider.parse_intent()`
  - Create `src/api/explain.py` — `POST /api/v1/explain` endpoint
  - Add provider to app state via `request.app.state.llm_provider`

  **Must NOT do**:
  - Do NOT wire the real `github-copilot-sdk` yet (T27 handles that)
  - Do not implement actual mission parsing logic (T28 handles that)
  - Do not add Redpanda consumers yet

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T2, T3, T4, T5, T7)
  - **Blocks**: T26, T27, T28, T29
  - **Blocked By**: None

  **References**:
  - `packages/shared-types/python/schemas.py` (T3) — import `MissionPlan`, `ExplanationEvent`
  - Python ABC: https://docs.python.org/3/library/abc.html

  **Acceptance Criteria**:
  - [ ] `curl -sf http://localhost:8002/health` returns `{"status":"ok","service":"copilot-intent"}`
  - [ ] `curl -sf -X POST http://localhost:8002/api/v1/intent/parse -H "Content-Type: application/json" -d '{"text":"test","fleet_state":{}}'` returns valid JSON with `objectives` key
  - [ ] pytest passes with test for mock provider returning expected structure

  **QA Scenarios**:
  ```
  Scenario: Mock intent parse returns valid MissionPlan
    Tool: Bash
    Steps:
      1. docker compose up -d copilot-intent && sleep 5
      2. curl -sf -X POST http://localhost:8002/api/v1/intent/parse -H "Content-Type: application/json" -d '{"text":"Search sector A1","fleet_state":{}}' | python3 -c "import sys,json; d=json.load(sys.stdin); assert len(d['objectives'])>0; print('OK')"
    Expected Result: prints "OK"
    Evidence: .sisyphus/evidence/task-6-intent-mock.txt
  ```

  **Commit**: YES (group with Phase 1)

---

- [ ] 7. Web app scaffold — React + MapLibre blank map

  **What to do**:
  - Create `apps/web/` with Vite + React + TypeScript template:
    - `pnpm create vite apps/web --template react-ts`
    - Add dependencies: `maplibre-gl`, `@maplibre/maplibre-react-components`, `zustand`, `@tanstack/react-table`, `@tanstack/react-query`
    - Add dev dependencies: `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom`, `@playwright/test`
  - Create `apps/web/src/App.tsx` — shell layout with 8 named panel slots (mission-planning, live-theater, swarm-roster, team-command, alerts, explainability, replay, metrics) — use CSS Grid
  - Create `apps/web/src/components/TheaterMap.tsx` — MapLibre GL map centered on a synthetic 100x100km theater, dark tactical style, `maplibre-gl` `Map` component with empty source layers (assets, teams, exclusion-zones, coverage)
  - Use free tile source: `https://demotiles.maplibre.org/style.json` for dev (configurable via env var `VITE_MAP_STYLE`)
  - Create `apps/web/src/store/` — Zustand stores: `useSimStore` (assets, tick, status), `useMissionStore` (mission, objectives, teams), `useUIStore` (selected entity, active panel)
  - Create `apps/web/src/hooks/useWebSocket.ts` — single WebSocket connection hook that connects to `ws://localhost:8000/ws` and dispatches messages to correct Zustand store based on `message.type`
  - Add `vitest.config.ts` and a smoke test: `App renders without crashing`

  **Must NOT do**:
  - No real data yet — stores initialized with empty state
  - No panel implementations yet (they come per-phase)
  - No Tailwind or heavy CSS frameworks — simple CSS modules or inline styles

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 1 (with T1, T2, T3, T4, T5, T6)
  - **Blocks**: T17 (WebSocket bridge), T21 (team panel), T25 (planning panel), T29 (explainability panel), T37 (replay UI), T38 (metrics)
  - **Blocked By**: None

  **References**:
  - MapLibre GL JS: https://maplibre.org/maplibre-gl-js/docs/
  - Zustand: https://zustand.docs.pmnd.rs/

  **Acceptance Criteria**:
  - [ ] `pnpm --filter @asos/web dev` starts Vite dev server on port 5173
  - [ ] Browser opens `http://localhost:5173` — map renders (dark tactical style, no errors in console)
  - [ ] `pnpm --filter @asos/web test` passes (smoke test)
  - [ ] `pnpm --filter @asos/web build` exits 0

  **QA Scenarios**:
  ```
  Scenario: Map renders in browser
    Tool: Playwright
    Preconditions: pnpm --filter @asos/web dev running
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for selector ".maplibregl-canvas" to be visible (timeout: 10s)
      3. Assert no console errors with message containing "Error"
      4. Take screenshot: apps/web-map-render.png
    Expected Result: Map canvas visible, no console errors
    Evidence: .sisyphus/evidence/task-7-map-render.png

  Scenario: Zustand stores initialize empty
    Tool: Bash
    Steps:
      1. pnpm --filter @asos/web test -- --reporter=verbose
    Expected Result: All tests pass, 0 failures
    Evidence: .sisyphus/evidence/task-7-vitest.txt
  ```

  **Commit**: YES (group with Phase 1)

---

### Phase 2 — Data Model + Schema

- [ ] 8. SQLite schema + Alembic migrations

  **What to do**:
  - Add `alembic`, `sqlalchemy[asyncio]`, `aiosqlite` to `services/sim-engine/pyproject.toml`
  - Run `alembic init` in `services/sim-engine/src/` to create migration scaffolding
  - Create SQLAlchemy ORM models in `services/sim-engine/src/models/` for all 14 entities:
    - `Mission`: id (uuid), name, status (draft/active/completed/failed), seed (int), created_at, updated_at
    - `Objective`: id, mission_id (FK), type, description, region_geojson, priority, status
    - `Constraint`: id, mission_id (FK), type (battery_reserve/no_fly/comms_range), params_json, is_hard (bool)
    - `Phase`: id, mission_id (FK), sequence, name, status, started_at, ended_at
    - `Team`: id, mission_id (FK), name, type (isr/relay/decoy/ground), leader_asset_id (nullable FK), status
    - `Asset`: id, name, class (scout/relay/observer), team_id (nullable FK), status, autonomy_level, speed, range_m, battery_capacity
    - `Sensor`: id, asset_id (FK), type, range_m, fov_deg, detection_probability
    - `Link`: id, from_asset_id (FK), to_asset_id (FK), quality (0-1), latency_ms, is_active
    - `Contact`: id, mission_id (FK), detected_by_asset_id (FK), position_x, position_y, confidence (0-1), type, last_seen_at
    - `ThreatZone`: id, mission_id (FK), type (exclusion/signal_degradation), center_x, center_y, radius_m, intensity (0-1), active
    - `Event`: id (uuid), mission_id (FK), topic, event_type, entity_id, payload_json, timestamp (indexed)
    - `Assignment`: id, asset_id (FK), team_id (FK), objective_id (nullable FK), task_type, status, assigned_at
    - `Explanation`: id (uuid), entity_id, entity_type, what, why, what_changed, what_next, confidence, created_at
    - `ReplayFrame`: id, mission_id (FK), tick, state_snapshot_json, timestamp (indexed)
  - Create Alembic migration `0001_initial.py` with all table creations
  - Configure Alembic for async SQLite (`aiosqlite`) in `alembic.ini` and `env.py`
  - Apply migration via `alembic upgrade head` in Dockerfile entrypoint (before uvicorn starts)

  **Must NOT do**:
  - No PostGIS — SQLite only for MVP
  - No extra tables beyond these 14
  - Do not add business logic to models — pure ORM only

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (alongside T9, partial parallel with T10)
  - **Parallel Group**: Phase 2 (with T9)
  - **Blocks**: T9 (Pydantic models need table structure), T11 (seed data), T12–T17 (sim needs tables)
  - **Blocked By**: T4 (sim-engine scaffold must exist)

  **References**:
  - SQLAlchemy async: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
  - Alembic async: https://alembic.sqlalchemy.org/en/latest/cookbook.html#using-asyncio-with-alembic
  - `packages/shared-types/python/schemas.py` (T3) — entity field names must match

  **Acceptance Criteria**:
  - [ ] `alembic upgrade head` exits 0 inside container
  - [ ] `sqlite3 /data/asos.db .tables` lists all 14 tables
  - [ ] `python3 -c "from src.models import Mission, Asset, Team; print('OK')"` exits 0

  **QA Scenarios**:
  ```
  Scenario: All 14 tables created by migration
    Tool: Bash
    Steps:
      1. docker compose run --rm sim-engine alembic upgrade head
      2. docker compose exec sim-engine python3 -c "import sqlite3; conn=sqlite3.connect('/data/asos.db'); tables=conn.execute('SELECT name FROM sqlite_master WHERE type=table').fetchall(); assert len(tables)==14, f'Expected 14 got {len(tables)}'; print('OK')"
    Expected Result: prints "OK"
    Evidence: .sisyphus/evidence/task-8-migrations.txt
  ```

  **Commit**: YES (group with Phase 2)

---

- [ ] 9. Pydantic domain models + CRUD API

  **What to do**:
  - Create `services/sim-engine/src/schemas/` directory with Pydantic v2 response/request models for the primary CRUD entities (Mirror from `packages/shared-types/python/schemas.py` but with ORM-specific extensions):
    - `MissionCreate`, `MissionResponse`, `MissionList`
    - `TeamCreate`, `TeamResponse`
    - `AssetCreate`, `AssetResponse`, `AssetList`
    - `ObjectiveCreate`, `ObjectiveResponse`
  - Create `services/sim-engine/src/api/missions.py` — CRUD router for Mission (POST, GET, GET list, PATCH status)
  - Create `services/sim-engine/src/api/assets.py` — CRUD router for Asset (POST, GET, GET list, PATCH state)
  - Create `services/sim-engine/src/api/teams.py` — CRUD router for Team (POST, GET, GET list)
  - Create `services/sim-engine/src/db.py` — async SQLAlchemy engine + `get_db()` dependency
  - Register all routers in `main.py` under `/api/v1/` prefix
  - Write pytest tests in `tests/test_api.py` using `httpx.AsyncClient` for all endpoints (create + get + list)

  **Must NOT do**:
  - No simulation logic in API handlers — pure DB CRUD only
  - No websocket here (T17 handles that)
  - No Redpanda producer in CRUD handlers

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (alongside T8 for most of it)
  - **Parallel Group**: Phase 2 (with T8)
  - **Blocks**: T11 (seed data uses these endpoints), T12+ (sim reads Asset table)
  - **Blocked By**: T4 (scaffold), T8 (tables must exist for tests)

  **References**:
  - `services/sim-engine/src/models/` (T8) — ORM models to build schemas from
  - FastAPI CRUD patterns: https://fastapi.tiangolo.com/tutorial/sql-databases/
  - httpx AsyncClient testing: https://www.python-httpx.org/async/

  **Acceptance Criteria**:
  - [ ] `POST /api/v1/missions` returns 201 with `id` field
  - [ ] `GET /api/v1/missions` returns list
  - [ ] `POST /api/v1/assets` returns 201
  - [ ] `GET /api/v1/assets` returns list
  - [ ] pytest passes for all CRUD tests

  **QA Scenarios**:
  ```
  Scenario: Full CRUD lifecycle for Mission
    Tool: Bash
    Steps:
      1. ID=$(curl -sf -X POST http://localhost:8000/api/v1/missions -H "Content-Type: application/json" -d '{"name":"Test Mission","seed":42}' | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
      2. curl -sf http://localhost:8000/api/v1/missions/$ID | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['name']=='Test Mission'"
      3. curl -sf http://localhost:8000/api/v1/missions | python3 -c "import sys,json; d=json.load(sys.stdin); assert len(d)>0"
    Expected Result: All 3 assertions pass
    Evidence: .sisyphus/evidence/task-9-crud.txt
  ```

  **Commit**: YES (group with Phase 2)

---

- [ ] 10. DuckDB replay schema + writer module

  **What to do**:
  - Add `duckdb` to `services/sim-engine/pyproject.toml`
  - Create `services/sim-engine/src/replay/db.py`:
    - Initialize DuckDB at path from `config.DUCKDB_PATH`
    - Create tables on startup:
      - `event_log(event_id VARCHAR, mission_id VARCHAR, topic VARCHAR, event_type VARCHAR, entity_id VARCHAR, payload JSON, tick INT, timestamp TIMESTAMP)` — append-only, indexed on `(mission_id, tick)`
      - `replay_frames(frame_id VARCHAR, mission_id VARCHAR, tick INT, assets_snapshot JSON, teams_snapshot JSON, contacts_snapshot JSON, timestamp TIMESTAMP)` — indexed on `(mission_id, tick)`
      - `mission_metrics(mission_id VARCHAR, tick INT, asset_count INT, assets_alive INT, coverage_pct FLOAT, relay_uptime FLOAT, avg_battery FLOAT, timestamp TIMESTAMP)`
    - Create `EventLogWriter` class with `async def write_event(event: dict)` — inserts into `event_log`
    - Create `ReplayFrameWriter` class with `async def write_frame(frame: dict)` — inserts into `replay_frames`
    - Only sim-engine writes to DuckDB — enforce by design (no DuckDB import in other services)
  - Write pytest test: insert 5 events, query them back, assert order preserved

  **Must NOT do**:
  - DuckDB writes only from sim-engine (never from orchestrator or copilot-intent)
  - No concurrent writers — single writer singleton
  - No Postgres — DuckDB only for analytics

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Phase 2 (with T8, T9)
  - **Blocks**: T34 (event log capture), T35 (replay engine), T36 (metrics)
  - **Blocked By**: T4 (sim-engine scaffold)

  **References**:
  - DuckDB Python: https://duckdb.org/docs/api/python/overview
  - `packages/shared-types/python/schemas.py` (T3) — event field names

  **Acceptance Criteria**:
  - [ ] `EventLogWriter` inserts and queries without error
  - [ ] pytest test: 5 inserted events returned in timestamp order
  - [ ] DuckDB file created at configured path on startup

  **QA Scenarios**:
  ```
  Scenario: Event log write and read
    Tool: Bash
    Steps:
      1. docker compose exec sim-engine python3 -c "import asyncio; from src.replay.db import EventLogWriter; w=EventLogWriter(); asyncio.run(w.write_event({'event_id':'e1','mission_id':'m1','topic':'events','event_type':'test','entity_id':'a1','payload':{},'tick':1,'timestamp':'2026-01-01T00:00:00'})); import duckdb; conn=duckdb.connect('/data/asos.duckdb'); r=conn.execute('SELECT COUNT(*) FROM event_log WHERE mission_id=?',['m1']).fetchone(); assert r[0]==1; print('OK')"
    Expected Result: prints "OK"
    Evidence: .sisyphus/evidence/task-10-duckdb.txt
  ```

  **Commit**: YES (group with Phase 2)

---

- [ ] 11. Seed data generator + validation script

  **What to do**:
  - Create `services/sim-engine/src/seed.py` — a Python script that POSTs to the CRUD API to create a complete starting dataset:
    - 1 Mission: `"Demo Mission Alpha"`, seed=42, status=draft
    - 3 Teams: `ISR-Team-1` (isr), `Relay-Team-1` (relay), `Decoy-Team-1` (decoy)
    - 30 Assets: 15 scouts (class=scout, team=ISR-Team-1), 10 relay units (class=relay, team=Relay-Team-1), 5 decoys (class=observer, team=Decoy-Team-1) — realistic speed/range/battery values
    - 4 Objectives on the mission: search_sector (B2-D4), confirm_contact, maintain_relay, preserve_reserve_30pct
    - 2 Constraints: battery_reserve=0.3, no_fly_zone (center 50,50 radius 10)
    - 2 ThreatZones: exclusion (center 60,40, radius 8), signal_degradation (center 30,70, radius 15, intensity=0.7)
  - Create `scripts/validate-seed.sh` — curl-based script that GETs each entity type and asserts correct counts
  - Add `make seed` target in Makefile that runs `docker compose exec sim-engine python3 src/seed.py`

  **Must NOT do**:
  - No hardcoded IDs — use UUIDs generated at runtime
  - No direct DB writes — must use REST API only (validates T9)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO — requires T9 CRUD API to exist
  - **Parallel Group**: Sequential after T8+T9
  - **Blocks**: T12 (sim needs assets in DB), T18 (team leaders need teams)
  - **Blocked By**: T8 (migrations), T9 (CRUD endpoints)

  **References**:
  - `services/sim-engine/src/api/` (T9) — endpoint paths and request shapes

  **Acceptance Criteria**:
  - [ ] `make seed` runs without error
  - [ ] `bash scripts/validate-seed.sh` passes all assertions: 1 mission, 3 teams, 30 assets, 4 objectives, 2 constraints, 2 threat zones

  **QA Scenarios**:
  ```
  Scenario: Seed creates correct entity counts
    Tool: Bash
    Steps:
      1. docker compose up -d sim-engine && sleep 5
      2. make seed
      3. curl -sf http://localhost:8000/api/v1/assets | python3 -c "import sys,json; d=json.load(sys.stdin); assert len(d)==30, f'Expected 30 assets got {len(d)}'"
      4. curl -sf http://localhost:8000/api/v1/teams | python3 -c "import sys,json; d=json.load(sys.stdin); assert len(d)==3"
      5. curl -sf http://localhost:8000/api/v1/missions | python3 -c "import sys,json; d=json.load(sys.stdin); assert len(d)==1"
    Expected Result: All assertions pass
    Evidence: .sisyphus/evidence/task-11-seed.txt
  ```

  **Commit**: YES (group with Phase 2)

---

### Phase 3 — World Simulation Engine

- [ ] 12. 2D theater model

  **What to do**:
  - Create `services/sim-engine/src/engine/theater.py`:
    - `Theater` class: 100×100 grid of `TerrainCell` objects
    - `TerrainCell`: `cell_type` (open/obstacle/road/building), `movement_cost` (1.0–5.0), `visibility_modifier` (0.0–1.0)
    - Theater initializer: use seeded `random.Random(seed)` to generate terrain — 10% obstacles, 5% roads, variable visibility
    - Coordinate system: (0,0) = top-left, (100,100) = bottom-right, each cell = 1km
    - `Theater.get_cell(x, y)` — returns `TerrainCell`
    - `Theater.line_of_sight(from_pos, to_pos)` — Bresenham's line algorithm, returns `(bool, float)` = (unobstructed, quality_modifier)
    - `Theater.serialize()` — returns dict for seeding the frontend map
    - `Theater.get_valid_positions(n, seed)` — returns `n` non-obstacle positions for asset spawning
  - Create `services/sim-engine/src/engine/world.py`:
    - `WorldState` dataclass holding current tick, all asset positions, all contact positions, all active threat zones
    - Must be serializable to JSON for `ReplayFrame` snapshots

  **Must NOT do**:
  - No 3D — 2D grid only
  - No real terrain data — synthetic only
  - No A* pathfinding — direct waypoint movement

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (alongside T13)
  - **Parallel Group**: Phase 3 first wave (with T13)
  - **Blocks**: T13 (sim loop uses theater), T14 (agents use theater for movement), T16 (sensors use line-of-sight)
  - **Blocked By**: T4 (scaffold), T8 (models)

  **References**:
  - Bresenham line algorithm: standard algorithm, no external dep needed
  - `services/sim-engine/src/models/` (T8) — ThreatZone, Asset model fields
  - `services/sim-engine/src/seed.py` (T11) — theater seed value

  **Acceptance Criteria**:
  - [ ] `Theater(seed=42).get_cell(0,0)` returns a `TerrainCell`
  - [ ] `Theater.line_of_sight((0,0),(10,10))` returns a tuple `(bool, float)`
  - [ ] `Theater.get_valid_positions(30, seed=42)` returns exactly 30 positions
  - [ ] pytest unit tests pass for all three methods

  **QA Scenarios**:
  ```
  Scenario: Theater generates consistent terrain from seed
    Tool: Bash
    Steps:
      1. docker compose exec sim-engine python3 -c "from src.engine.theater import Theater; t1=Theater(seed=42); t2=Theater(seed=42); assert t1.serialize()==t2.serialize(), 'Non-deterministic'; print('Deterministic OK')"
    Expected Result: prints "Deterministic OK"
    Evidence: .sisyphus/evidence/task-12-theater-determinism.txt
  ```

  **Commit**: YES (group with Phase 3)

---

- [ ] 13. Simulation tick loop + Redpanda telemetry producer

  **What to do**:
  - Create `services/sim-engine/src/engine/sim_loop.py`:
    - `SimLoop` class with `async def run()` method — infinite loop ticking at `SIM_TICK_HZ` (default 1Hz)
    - Each tick: increment tick counter, call `world.step()`, produce `AssetTelemetryEvent` for EVERY asset to Redpanda topic `telemetry` (partition key = `asset_id`)
    - Use `aiokafka.AIOKafkaProducer` with `bootstrap_servers=config.REDPANDA_BROKERS`
    - Serialize events with Pydantic `.model_dump_json()`
    - Tick counter persisted in memory (not DB) — DB writes happen via DuckDB event log (T34)
    - Add `GET /api/v1/sim/status` → `{tick, asset_count, running, seed}`
    - Add `POST /api/v1/sim/start` and `POST /api/v1/sim/stop`
    - Start `SimLoop` in FastAPI lifespan `asyncio.create_task(sim_loop.run())`
  - Seed the sim: on start, load all assets from SQLite, place them at seeded random valid positions (using `Theater.get_valid_positions()`), set all to `idle` state

  **Must NOT do**:
  - No synchronous blocking in tick loop — must be `async`
  - No per-tick SQLite writes — only Redpanda + DuckDB writes
  - No pathfinding yet — assets start idle at spawn positions

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (alongside T12)
  - **Parallel Group**: Phase 3 first wave (with T12)
  - **Blocks**: T14 (agents need tick loop), T17 (WebSocket reads telemetry from Redpanda)
  - **Blocked By**: T4 (scaffold), T8 (assets in DB), T11 (seed data for assets)

  **References**:
  - aiokafka producer: https://aiokafka.readthedocs.io/en/stable/producer.html
  - `packages/shared-types/python/schemas.py` (T3) — `AssetTelemetryEvent` Pydantic model
  - `services/sim-engine/src/engine/theater.py` (T12) — `get_valid_positions()`

  **Acceptance Criteria**:
  - [ ] `POST /api/v1/sim/start` returns 200 and sim starts ticking
  - [ ] `GET /api/v1/sim/status` returns `{tick: N, running: true}` where N increments per second
  - [ ] `docker compose exec redpanda-0 rpk topic consume telemetry --num 5` returns 5 valid JSON events
  - [ ] All events have valid `asset_id`, `position`, `battery` fields

  **QA Scenarios**:
  ```
  Scenario: Telemetry events flowing to Redpanda
    Tool: Bash
    Steps:
      1. curl -sf -X POST http://localhost:8000/api/v1/sim/start
      2. sleep 5
      3. docker compose exec redpanda-0 rpk topic consume telemetry --num 10 --offset start | python3 -c "import sys,json; events=[json.loads(l) for l in sys.stdin if l.strip()]; assert len(events)>=10; [e['asset_id'] for e in events]; print(f'{len(events)} telemetry events OK')"
    Expected Result: 10+ events with asset_id fields
    Evidence: .sisyphus/evidence/task-13-telemetry-flow.txt
  ```

  **Commit**: YES (group with Phase 3)

---

- [ ] 14. Asset agent state machine

  **What to do**:
  - Create `services/sim-engine/src/engine/asset_agent.py`:
    - `AssetAgent` class wrapping an `Asset` DB record with runtime state
    - States: `idle`, `transit`, `execute`, `return_to_base`, `lost_link`, `emergency_land`, `waiting`, `shadow`, `decoy_run`
    - `AssetAgent.tick(world_state, assignment, comms_quality)` — one step of state machine logic:
      - `idle`: wait for assignment
      - `transit`: move toward waypoint at asset speed; on arrival → `execute`
      - `execute`: perform task behavior (search/relay/observe) — stub for now (emits `executing` event)
      - `return_to_base`: move toward spawn position; on arrival → `idle`
      - `lost_link`: if comms_quality < 0.1 for > 3 ticks → `return_to_base` (disconnected autonomy)
      - `emergency_land`: move to nearest safe cell, stop
    - Movement: linear interpolation toward waypoint, speed limited by `asset.speed` and `terrain.movement_cost`
    - Emit `events` topic event on state transitions: `AssetStateChangedEvent`
    - Store runtime state in memory (not SQLite per tick) — only persist on major transitions
  - Create `services/sim-engine/src/engine/asset_manager.py`:
    - `AssetManager` manages all `AssetAgent` instances
    - `AssetManager.step(world_state)` — calls `tick()` on all agents, collects updated positions

  **Must NOT do**:
  - No A* or RRT — simple linear movement only
  - No collision avoidance beyond simple separation force (optional bonus)
  - No per-tick SQLite writes for position

  **Recommended Agent Profile**:
  - **Category**: `deep`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (alongside T15, T16)
  - **Parallel Group**: Phase 3 second wave (with T15, T16)
  - **Blocks**: T17 (WebSocket shows agent positions), T18 (team leaders send assignments to agents)
  - **Blocked By**: T12 (theater for movement), T13 (tick loop calls agents)

  **References**:
  - `services/sim-engine/src/engine/theater.py` (T12) — movement cost, line of sight
  - `packages/shared-types/python/schemas.py` (T3) — `AssetTelemetryEvent` state field values
  - `services/sim-engine/src/models/asset.py` (T8) — Asset fields (speed, range_m)

  **Acceptance Criteria**:
  - [ ] Asset in `idle` state stays at spawn position
  - [ ] Asset given waypoint transitions to `transit`, moves toward it at correct speed, transitions to `execute` on arrival
  - [ ] Asset with `comms_quality=0.0` for 3 ticks transitions to `lost_link` then `return_to_base`
  - [ ] pytest unit test covers all 5 state transitions

  **QA Scenarios**:
  ```
  Scenario: Asset moves from idle to execute via transit
    Tool: Bash
    Steps:
      1. docker compose exec sim-engine python3 -c "
from src.engine.asset_agent import AssetAgent
from src.models import Asset
a = Asset(id='a1', name='Scout-1', class_='scout', speed=5.0, range_m=50000, battery_capacity=1.0)
agent = AssetAgent(a, spawn=(10,10))
agent.assign_waypoint((20,20))
assert agent.state == 'transit'
for _ in range(20): agent.tick_movement()
assert agent.state == 'execute', f'Expected execute got {agent.state}'
print('State machine OK')"
    Expected Result: prints "State machine OK"
    Evidence: .sisyphus/evidence/task-14-state-machine.txt
  ```

  **Commit**: YES (group with Phase 3)

---

- [ ] 15. Battery + Comms Quality Model

  **What to do**:
  - In `services/sim-engine/sim/models/battery.py`: implement `BatteryModel` class
    - Fields: `capacity: float = 1.0`, `charge: float = 1.0`, `drain_per_tick: float` (class-specific: scout=0.003, relay=0.002, observer=0.0025)
    - Method `tick(state: str) -> float`: returns new charge level; drain multiplier 1.0 for transit/execute, 0.5 for idle, 0.0 for emergency_land
    - Property `is_critical: bool` → charge < 0.15
    - Property `is_depleted: bool` → charge <= 0.0
  - In `services/sim-engine/sim/models/comms.py`: implement `CommsModel` class
    - Fields: `quality: float = 1.0` (0.0–1.0), `packet_loss_rate: float = 0.0`
    - Method `apply_zone(degradation: float)`: sets quality to `max(0.0, 1.0 - degradation)`
    - Method `tick()`: quality recovers toward 1.0 at rate 0.05/tick when no zone applied
    - Property `is_lost: bool` → quality < 0.1
  - In `AssetAgent`, wire both models: call `battery.tick()` and `comms.tick()` each simulation tick; if `battery.is_critical` and state not already `return_to_base`, transition to `return_to_base`; if `battery.is_depleted`, transition to `emergency_land`
  - Write unit tests: `services/sim-engine/tests/test_battery.py` and `tests/test_comms.py`
  - Tests: battery drains correctly per class, critical threshold triggers return, comms quality recovers

  **Must NOT do**:
  - No real electrochemical models — simple linear drain only
  - No RF propagation physics — quality is a plain float
  - No persistent battery state to SQLite (in-memory only per tick)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Two small model classes, pure Python, no external dependencies
  - **Skills**: []
  - **Skills Evaluated but Omitted**:
    - `playwright`: no UI involved

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 3 (with T16) — both are pure model additions to sim-engine
  - **Blocks**: T17 (WebSocket bridge needs AssetAgent fully modelled)
  - **Blocked By**: T14 (AssetAgent state machine must exist to wire battery transitions)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/agents/asset_agent.py` — wire `battery.tick()` and `comms.tick()` into the existing `tick()` method

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_battery.py` → PASS
  - [ ] `pytest services/sim-engine/tests/test_comms.py` → PASS

  **QA Scenarios**:
  ```
  Scenario: Battery drain triggers return_to_base at critical threshold
    Tool: Bash (python3 REPL)
    Preconditions: Asset in 'transit' state, BatteryModel initialized at charge=0.16
    Steps:
      1. Run: python3 -c "
  from sim.models.battery import BatteryModel
  from sim.agents.asset_agent import AssetAgent
  from shared_types.domain import Asset
  a = Asset(id='a1', name='Scout-1', class_='scout', speed=5.0, range_m=50000, battery_capacity=1.0)
  agent = AssetAgent(a, spawn=(10,10))
  agent.battery.charge = 0.16
  agent.assign_waypoint((50,50))
  for _ in range(5): agent.tick()
  assert agent.state in ('return_to_base', 'transit'), f'Got {agent.state}'
  agent.battery.charge = 0.14
  agent.tick()
  assert agent.state == 'return_to_base', f'Expected return_to_base got {agent.state}'
  print('Battery model OK')"
      2. Verify: prints "Battery model OK"
    Expected Result: prints "Battery model OK"
    Failure Indicators: AssertionError or any exception
    Evidence: .sisyphus/evidence/task-15-battery.txt

  Scenario: Comms quality degraded and recovers
    Tool: Bash (python3 REPL)
    Preconditions: CommsModel default state
    Steps:
      1. Run: python3 -c "
  from sim.models.comms import CommsModel
  c = CommsModel()
  c.apply_zone(0.9)
  assert c.quality == 0.1, f'Expected 0.1 got {c.quality}'
  assert not c.is_lost
  c.apply_zone(0.95)
  assert c.is_lost, 'Should be lost at quality 0.05'
  c2 = CommsModel()
  c2.apply_zone(0.5)
  c2.tick()
  assert c2.quality > 0.5, 'Quality should recover'
  print('Comms model OK')"
      2. Verify: prints "Comms model OK"
    Expected Result: prints "Comms model OK"
    Failure Indicators: AssertionError
    Evidence: .sisyphus/evidence/task-15-comms.txt
  ```

  **Evidence to Capture**:
  - [ ] task-15-battery.txt
  - [ ] task-15-comms.txt

  **Commit**: YES (group with Phase 3)

---

- [ ] 16. Sensor Detection Model

  **What to do**:
  - In `services/sim-engine/sim/models/sensor.py`: implement `SensorModel` class
    - Fields: `range_cells: int` (scout=8, relay=4, observer=12), `fov_degrees: float` (scout=60, relay=360, observer=45)
    - Method `get_contacts(agent_pos: tuple[int,int], all_assets: list[AssetSnapshot], comms_quality: float) -> list[Contact]`:
      - Returns assets within `range_cells` Euclidean distance
      - Filters by `fov_degrees` arc centred on asset heading (heading is last movement direction, default 0°)
      - If `comms_quality < 0.5`: randomly drops 30% of contacts (using seeded RNG passed in)
      - Contact fields: `id`, `pos`, `class_`, `confidence: float` (1.0 if direct, 0.5 if through relay)
    - Write unit tests: `services/sim-engine/tests/test_sensor.py`
    - Tests: range clipping, FoV filtering, comms-degraded drop rate, full-360 relay sensor always sees in-range assets

  **Must NOT do**:
  - No ray-casting or occlusion — pure geometric distance + angle only
  - No terrain line-of-sight blocking (LoS is handled by theater model in T12, not sensor)
  - No contact persistence across ticks (stateless per call)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Pure geometry math, stateless model, minimal dependencies
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 3 (with T15)
  - **Blocks**: T17 (complete sensor snapshot needed before WebSocket bridge serializes contacts)
  - **Blocked By**: T12 (theater model provides grid context), T14 (AssetAgent provides heading)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/world/theater.py` (T12) — coordinate system (100×100 grid, cell-based)
  - `services/sim-engine/sim/agents/asset_agent.py` (T14) — `AssetSnapshot` shape and heading field

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `Contact` Pydantic model (id, pos, class_, confidence)

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_sensor.py` → PASS (≥6 tests)

  **QA Scenarios**:
  ```
  Scenario: Observer detects asset within range and FoV
    Tool: Bash (python3 REPL)
    Preconditions: SensorModel for observer, one asset at (10,10), observer at (10,5) facing north (0°)
    Steps:
      1. Run: python3 -c "
  import random
  from sim.models.sensor import SensorModel
  from shared_types.domain import AssetSnapshot
  rng = random.Random(42)
  sm = SensorModel(range_cells=12, fov_degrees=45)
  targets = [AssetSnapshot(id='t1', pos=(10,10), class_='scout', heading=0)]
  contacts = sm.get_contacts((10,5), targets, comms_quality=1.0, rng=rng)
  assert len(contacts) == 1, f'Expected 1 contact, got {len(contacts)}'
  assert contacts[0].id == 't1'
  print('Sensor detection OK')"
      2. Verify: prints "Sensor detection OK"
    Expected Result: prints "Sensor detection OK"
    Failure Indicators: AssertionError, wrong count
    Evidence: .sisyphus/evidence/task-16-sensor-detect.txt

  Scenario: Comms degraded drops ~30% of contacts
    Tool: Bash (python3 REPL)
    Preconditions: SensorModel relay (360° FoV), 20 assets within range, comms_quality=0.3
    Steps:
      1. Run: python3 -c "
  import random
  from sim.models.sensor import SensorModel
  from shared_types.domain import AssetSnapshot
  rng = random.Random(42)
  sm = SensorModel(range_cells=4, fov_degrees=360)
  targets = [AssetSnapshot(id=f't{i}', pos=(5+i%4, 5+i//4), class_='scout', heading=0) for i in range(20)]
  contacts = sm.get_contacts((5,5), targets, comms_quality=0.3, rng=rng)
  dropped = 20 - len(contacts)
  assert 3 <= dropped <= 10, f'Expected ~30% drop (6±4), got {dropped} dropped'
  print(f'Comms drop OK: {dropped} dropped')"
      2. Verify: prints "Comms drop OK: N dropped" with 3≤N≤10
    Expected Result: reasonable drop count confirming stochastic filter
    Failure Indicators: 0 dropped or all 20 dropped
    Evidence: .sisyphus/evidence/task-16-sensor-comms-drop.txt
  ```

  **Evidence to Capture**:
  - [ ] task-16-sensor-detect.txt
  - [ ] task-16-sensor-comms-drop.txt

  **Commit**: YES (group with Phase 3)

---

- [ ] 17. WebSocket Bridge + Frontend Live Map

  **What to do**:
  - In `services/sim-engine/sim/ws/bridge.py`: implement FastAPI WebSocket endpoint `GET /ws/sim`
    - On connect: send current `SimSnapshot` (all asset states, tick, mission_id) as JSON
    - Every sim tick (1 Hz): broadcast `SimTickEvent` to all connected clients
    - `SimTickEvent` shape: `{ tick: int, assets: AssetSnapshot[], contacts: Contact[], alerts: Alert[] }`
    - Max 10 simultaneous connections; reject 11th with `4008 Too Many Connections`
    - On disconnect: clean up connection from broadcast list
  - In `services/sim-engine/main.py`: register WebSocket router; run sim tick loop as `asyncio` background task started on app startup (`@app.on_event("startup")`)
  - In `apps/web/src/stores/simStore.ts`: add Zustand store slice
    - `wsStatus: 'connecting' | 'connected' | 'disconnected' | 'error'`
    - `assets: AssetSnapshot[]`, `tick: number`, `contacts: Contact[]`
    - `connect(url: string)`: opens WebSocket, parses JSON messages, updates state
    - `disconnect()`: closes WebSocket cleanly
  - In `apps/web/src/components/TacticalMap.tsx`: render `assets` from store as MapLibre `GeoJSON` layer
    - Each asset = circle marker, colour by class (scout=blue, relay=green, observer=orange), size by battery level (larger = more charge)
    - Show asset ID tooltip on hover
    - Update on every `tick` state change (Zustand subscription)
  - Write integration test: `services/sim-engine/tests/test_ws_bridge.py` using `httpx` async test client

  **Must NOT do**:
  - No direct Redpanda HTTP Proxy on frontend (all WS traffic via this bridge)
  - No UI component before its backing API exists (map panel already scaffolded in T7)
  - No reconnect logic in this task (add in Phase 7)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: Frontend map rendering + Zustand store wiring + WebSocket client logic
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential — depends on T15 and T16 (models must be complete for SimSnapshot)
  - **Blocks**: T21 (team UI panel consumes same WS stream), T25 (planning UI), T29 (explainability panel)
  - **Blocked By**: T15, T16

  **References**:

  **Pattern References**:
  - `apps/web/src/App.tsx` (T7) — existing 8-panel layout slots, MapLibre map instance
  - `apps/web/src/stores/` (T7) — existing Zustand store setup pattern
  - `services/sim-engine/main.py` (T4) — FastAPI app instance to register router on

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `SimTickEvent`, `AssetSnapshot`, `Contact` shapes
  - `packages/shared-types/src/index.ts` — TypeScript equivalents for frontend store typing

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_ws_bridge.py` → PASS
  - [ ] WS connects: `wscat -c ws://localhost:8000/ws/sim` → receives JSON within 2s

  **QA Scenarios**:
  ```
  Scenario: WebSocket delivers sim tick to connected client
    Tool: Bash (wscat / curl)
    Preconditions: docker compose up -d, all services healthy
    Steps:
      1. Run: docker compose exec sim-engine python3 -c "
  import asyncio, json, websockets
  async def check():
      async with websockets.connect('ws://localhost:8000/ws/sim') as ws:
          msg = await asyncio.wait_for(ws.recv(), timeout=3)
          d = json.loads(msg)
          assert 'tick' in d and 'assets' in d, f'Bad shape: {d.keys()}'
          print(f'WS OK tick={d[\"tick\"]} assets={len(d[\"assets\"])}')
  asyncio.run(check())"
      2. Verify: prints "WS OK tick=N assets=M" with M≥0
    Expected Result: valid SimTickEvent received within 3s
    Failure Indicators: timeout, JSON parse error, missing keys
    Evidence: .sisyphus/evidence/task-17-ws-tick.txt

  Scenario: Frontend tactical map renders asset markers
    Tool: Playwright
    Preconditions: `pnpm dev` running (port 5173), sim-engine running, WS connected
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for selector `.tactical-map canvas` with timeout 10s
      3. Wait for selector `[data-testid="asset-marker"]` with timeout 15s (first tick)
      4. Assert: at least 1 element matching `[data-testid="asset-marker"]` exists
      5. Screenshot: full page
    Expected Result: map canvas visible, at least 1 asset marker rendered
    Failure Indicators: canvas not found, no asset markers after 15s
    Evidence: .sisyphus/evidence/task-17-map-render.png

  Scenario: 11th connection is rejected
    Tool: Bash
    Preconditions: sim-engine running
    Steps:
      1. Open 10 WS connections in parallel via python3 asyncio
      2. Attempt 11th connection
      3. Assert: 11th receives close code 4008
    Expected Result: close code 4008
    Failure Indicators: 11th connection accepted, or different close code
    Evidence: .sisyphus/evidence/task-17-ws-reject.txt
  ```

  **Evidence to Capture**:
  - [ ] task-17-ws-tick.txt
  - [ ] task-17-map-render.png
  - [ ] task-17-ws-reject.txt

  **Commit**: YES (group with Phase 3)

---

## Phase 4 — Team Hierarchy

> **Phase Gate**: Phase 3 must be fully complete (all QA scenarios passing) before Phase 4 begins.
> Tasks T18–T21 can run in parallel within this phase.

- [ ] 18. Team Leader Agent

  **What to do**:
  - In `services/orchestrator/orchestrator/agents/team_leader.py`: implement `TeamLeader` class
    - Fields: `team_id: str`, `sector: Sector` (bounding box on 100×100 grid), `role: str` (search/relay/observe), `assigned_assets: list[str]` (asset IDs)
    - Method `receive_assignment(assignment: TeamAssignment)`: stores objectives for this team, emits `TeamAssignedEvent` to Redpanda `events` topic
    - Method `tick(asset_snapshots: list[AssetSnapshot]) -> list[AssetCommand]`:
      - For each assigned asset: issue waypoint command toward nearest unvisited objective cell in sector
      - If asset.state == `lost_link`: skip (no command issued)
      - If asset.battery < 0.25: issue `return_to_base` command
      - Returns list of `AssetCommand` Pydantic models to publish to `commands` topic
    - Method `handle_asset_lost(asset_id: str)`: remove from `assigned_assets`, log alert to `alerts` topic
  - In `services/orchestrator/orchestrator/consumers/sim_consumer.py`: aiokafka consumer for `telemetry` topic; on each `AssetTelemetryEvent`: update in-memory asset snapshot cache; call `team_leader.tick()` for the relevant team; publish resulting commands to `commands` topic
  - Write tests: `services/orchestrator/tests/test_team_leader.py`

  **Must NOT do**:
  - No A* or real pathfinding — waypoints are nearest grid cell to objective centroid
  - No cross-team coordination in this task (that's T22 orchestrator)
  - No direct DB writes — team state is in-memory; SQLite updates via events

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Multi-component coordination (Kafka consumer + agent logic + command publisher)
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4 (with T19, T20, T21)
  - **Blocks**: T22 (mission decomposition drives team assignment), T25 (planning UI reads team state)
  - **Blocked By**: T17 (Phase 3 gate)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/agents/asset_agent.py` (T14) — command/state pattern to mirror
  - `services/sim-engine/sim/producers/telemetry_producer.py` (T13) — Redpanda producer pattern (aiokafka)

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `AssetTelemetryEvent`, `AssetCommand`, `TeamAssignedEvent`, `Alert`
  - `packages/shared-types/src/domain.py` — `Team`, `Sector`, `TeamAssignment`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_team_leader.py` → PASS
  - [ ] `curl http://localhost:8001/api/v1/teams` → JSON array with 3 teams

  **QA Scenarios**:
  ```
  Scenario: TeamLeader issues waypoint commands to assigned assets
    Tool: Bash (python3 unit)
    Preconditions: TeamLeader with sector=(0,0,50,50), 3 assets assigned, all in idle state
    Steps:
      1. Run: python3 -c "
  from orchestrator.agents.team_leader import TeamLeader
  from shared_types.domain import Sector, AssetSnapshot
  tl = TeamLeader('team-alpha', Sector(0,0,50,50), 'search', ['a1','a2','a3'])
  snaps = [AssetSnapshot(id=f'a{i}', pos=(5*i,5), state='idle', battery=0.8, comms=1.0) for i in range(1,4)]
  cmds = tl.tick(snaps)
  assert len(cmds) == 3, f'Expected 3 commands, got {len(cmds)}'
  assert all(c.type == 'waypoint' for c in cmds), 'All should be waypoint'
  print('TeamLeader tick OK')"
      2. Verify: prints "TeamLeader tick OK"
    Expected Result: 3 waypoint commands issued
    Failure Indicators: AssertionError, wrong command count or type
    Evidence: .sisyphus/evidence/task-18-team-leader-tick.txt

  Scenario: Low-battery asset receives return_to_base command
    Tool: Bash (python3 unit)
    Preconditions: one asset with battery=0.20
    Steps:
      1. Run: python3 -c "
  from orchestrator.agents.team_leader import TeamLeader
  from shared_types.domain import Sector, AssetSnapshot
  tl = TeamLeader('team-alpha', Sector(0,0,50,50), 'search', ['a1'])
  snaps = [AssetSnapshot(id='a1', pos=(10,10), state='transit', battery=0.20, comms=1.0)]
  cmds = tl.tick(snaps)
  assert cmds[0].type == 'return_to_base', f'Expected return_to_base, got {cmds[0].type}'
  print('Low battery RTB OK')"
    Expected Result: prints "Low battery RTB OK"
    Failure Indicators: AssertionError
    Evidence: .sisyphus/evidence/task-18-low-battery-rtb.txt
  ```

  **Commit**: YES (group with Phase 4)

---

- [ ] 19. Greedy Asset Allocator

  **What to do**:
  - In `services/orchestrator/orchestrator/planning/allocator.py`: implement `GreedyAllocator` class
    - Method `allocate(teams: list[Team], assets: list[AssetSnapshot], objectives: list[Objective]) -> dict[str, list[str]]`:
      - Returns `{ team_id: [asset_id, ...] }` mapping
      - Algorithm: sort assets by battery descending; assign assets to teams round-robin weighted by team objective count; relay assets always assigned to `relay` role team; minimum 1 asset per team if pool allows
      - Input validation: raise `AllocationError` if no assets available
    - Method `reallocate(current: dict[str, list[str]], lost_assets: list[str], available: list[str]) -> dict[str, list[str]]`:
      - Removes lost assets, redistributes available assets to under-staffed teams (>2 assets deficit)
      - Returns updated allocation dict
  - In `services/orchestrator/orchestrator/api/v1/allocation.py`: REST endpoint `GET /api/v1/allocation` returning current allocation; `POST /api/v1/allocation/run` triggering manual reallocation
  - Write tests: `services/orchestrator/tests/test_allocator.py`

  **Must NOT do**:
  - No linear programming or optimization solver — greedy round-robin only
  - No cross-service calls to sim-engine — use asset snapshots from in-memory cache

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Pure algorithmic logic, no external services, small surface area
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4 (with T18, T20, T21)
  - **Blocks**: T22 (mission decomposition calls allocator)
  - **Blocked By**: T17 (Phase 3 gate)

  **References**:

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `Team`, `AssetSnapshot`, `Objective`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_allocator.py` → PASS
  - [ ] `curl http://localhost:8001/api/v1/allocation` → JSON allocation map

  **QA Scenarios**:
  ```
  Scenario: Allocator assigns 30 assets to 3 teams
    Tool: Bash (python3 unit)
    Preconditions: 3 teams, 30 assets, 4 objectives
    Steps:
      1. Run: python3 -c "
  from orchestrator.planning.allocator import GreedyAllocator
  from shared_types.domain import Team, AssetSnapshot, Objective, Sector
  teams = [Team(id=f't{i}', role='search', sector=Sector(0,0,50,50)) for i in range(3)]
  assets = [AssetSnapshot(id=f'a{i}', pos=(i,i), class_='scout', battery=1.0-i*0.01, state='idle', comms=1.0) for i in range(30)]
  objs = [Objective(id=f'o{i}', pos=(10*i,10)) for i in range(4)]
  alloc = GreedyAllocator()
  result = alloc.allocate(teams, assets, objs)
  total = sum(len(v) for v in result.values())
  assert total == 30, f'Expected 30, got {total}'
  assert all(len(v) >= 1 for v in result.values()), 'Each team must have >=1 asset'
  print('Allocator OK')"
      2. Verify: prints "Allocator OK"
    Expected Result: all 30 assets allocated, each team ≥1
    Failure Indicators: total != 30, any team has 0
    Evidence: .sisyphus/evidence/task-19-allocator.txt

  Scenario: AllocationError raised when no assets
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  from orchestrator.planning.allocator import GreedyAllocator, AllocationError
  from shared_types.domain import Team, Sector
  teams = [Team(id='t1', role='search', sector=Sector(0,0,50,50))]
  try:
      GreedyAllocator().allocate(teams, [], [])
      print('ERROR: should have raised')
  except AllocationError:
      print('AllocationError raised OK')"
    Expected Result: prints "AllocationError raised OK"
    Evidence: .sisyphus/evidence/task-19-allocation-error.txt
  ```

  **Commit**: YES (group with Phase 4)

---

- [ ] 20. Local Replan Trigger

  **What to do**:
  - In `services/orchestrator/orchestrator/planning/replan.py`: implement `ReplanTrigger` class
    - Method `check(team_id: str, events: list[DomainEvent]) -> ReplanDecision`:
      - Returns `ReplanDecision(should_replan: bool, reason: str, priority: str)`
      - Triggers replan if: ≥2 assets lost link in last 10 ticks, OR team battery average < 0.3, OR objective marked complete by all assigned assets
      - Priority: `high` if battery critical, `medium` for lost link, `low` for objective completion
    - Method `execute_replan(team_id: str, allocator: GreedyAllocator, current_state: SimState) -> TeamAssignment`:
      - Calls `allocator.reallocate()` with updated asset list
      - Returns new `TeamAssignment` to be published to `commands` topic
      - Emits `ReplanEvent` to Redpanda `events` topic with reason + new assignment
  - In `TeamLeader.tick()` (T18): after computing commands, call `replan_trigger.check()`; if `should_replan`, call `execute_replan()` and re-issue commands
  - Write tests: `services/orchestrator/tests/test_replan.py`

  **Must NOT do**:
  - No ML-based prediction of future states
  - No cascading replan across teams (each team replans independently)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Decision logic + trigger conditions, pure Python
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4 (with T18, T19, T21)
  - **Blocks**: T22 (orchestrator-level replan uses similar pattern)
  - **Blocked By**: T17, T18 (TeamLeader must exist to wire trigger into)

  **References**:

  **Pattern References**:
  - `services/orchestrator/orchestrator/agents/team_leader.py` (T18) — inject `ReplanTrigger` into `TeamLeader.tick()`

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `ReplanEvent`, `DomainEvent`, `TeamAssignment`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_replan.py` → PASS

  **QA Scenarios**:
  ```
  Scenario: Replan triggered when team battery average below 0.3
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  from orchestrator.planning.replan import ReplanTrigger
  from shared_types.domain import AssetSnapshot
  rt = ReplanTrigger()
  events = []  # no lost link events
  snaps = [AssetSnapshot(id=f'a{i}', pos=(i,i), state='transit', battery=0.20+i*0.01, comms=1.0) for i in range(5)]
  decision = rt.check('team-alpha', events, snaps)
  assert decision.should_replan, 'Should trigger replan at avg battery 0.22'
  assert decision.priority == 'high'
  print('Replan trigger OK')"
    Expected Result: prints "Replan trigger OK"
    Failure Indicators: should_replan is False, wrong priority
    Evidence: .sisyphus/evidence/task-20-replan-trigger.txt

  Scenario: No replan when team is healthy
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  from orchestrator.planning.replan import ReplanTrigger
  from shared_types.domain import AssetSnapshot
  rt = ReplanTrigger()
  snaps = [AssetSnapshot(id=f'a{i}', pos=(i,i), state='execute', battery=0.8, comms=1.0) for i in range(5)]
  decision = rt.check('team-alpha', [], snaps)
  assert not decision.should_replan, 'Should NOT replan healthy team'
  print('No replan OK')"
    Expected Result: prints "No replan OK"
    Evidence: .sisyphus/evidence/task-20-no-replan.txt
  ```

  **Commit**: YES (group with Phase 4)

---

- [ ] 21. Team Status UI Panel

  **What to do**:
  - In `apps/web/src/components/TeamPanel.tsx`: implement team status panel consuming WS stream
    - TanStack Table showing columns: Team ID, Role, Sector, Asset Count, Avg Battery %, Comms Quality, Status (Nominal/Degraded/Replanning)
    - Row colour coding: green (nominal), amber (battery <0.3 or comms <0.5), red (lost ≥2 assets)
    - Click row → filter map markers to only show that team's assets (via Zustand `activeTeamFilter` state)
    - Live update: table re-renders on every WS tick from `simStore.assets`
  - In `apps/web/src/stores/simStore.ts`: add `teamsSnapshot: TeamSnapshot[]` derived from `assets` grouping by `team_id`; add `activeTeamFilter: string | null`
  - Wire panel into panel slot 2 in the 8-panel layout (T7)

  **Must NOT do**:
  - No backend API call for team panel — data derived from WS stream only
  - No 3D or chart visualization — table only in this task

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: React table component + Zustand integration + live update rendering
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4 (with T18, T19, T20)
  - **Blocks**: T25 (planning UI panel reuses team filter state)
  - **Blocked By**: T17 (WS bridge must be live before panel can consume it)

  **References**:

  **Pattern References**:
  - `apps/web/src/App.tsx` (T7) — 8-panel layout, panel slot positions
  - `apps/web/src/stores/simStore.ts` (T17) — existing store structure to extend

  **API/Type References**:
  - `packages/shared-types/src/index.ts` — `AssetSnapshot`, `TeamSnapshot` TypeScript types

  **Acceptance Criteria**:
  - [ ] Team panel renders in browser with ≥3 team rows

  **QA Scenarios**:
  ```
  Scenario: Team panel shows 3 teams with asset counts
    Tool: Playwright
    Preconditions: Full stack running (docker compose up -d + pnpm dev)
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for selector `[data-testid="team-panel"]` timeout 10s
      3. Assert: count of `[data-testid="team-row"]` === 3
      4. Assert: each row has text matching regex /\d+ assets/
      5. Screenshot full panel
    Expected Result: 3 team rows each showing asset count
    Failure Indicators: panel not found, fewer than 3 rows
    Evidence: .sisyphus/evidence/task-21-team-panel.png

  Scenario: Clicking team row filters map markers
    Tool: Playwright
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for `[data-testid="team-row"]` (first row)
      3. Click first team row
      4. Assert: URL or store state shows `activeTeamFilter` set (check `[data-testid="map-filter-badge"]` text contains team ID)
      5. Assert: map markers count reduced to team's asset count only
    Expected Result: map filtered to selected team's assets
    Failure Indicators: no filter badge, all assets still shown
    Evidence: .sisyphus/evidence/task-21-team-filter.png
  ```

  **Commit**: YES (group with Phase 4)

---

## Phase 5 — Mission Orchestration

> **Phase Gate**: Phase 4 must be fully complete before Phase 5 begins.
> Tasks T22–T25 can run in parallel within this phase.

- [ ] 22. Mission Decomposition Engine

  **What to do**:
  - In `services/orchestrator/orchestrator/planning/decomposer.py`: implement `MissionDecomposer` class
    - Method `decompose(mission: Mission, teams: list[Team], constraints: list[Constraint]) -> MissionPlan`:
      - Splits mission `objectives` across teams by geographic proximity (nearest sector centroid)
      - Respects constraints: `min_reserve_pct` (keep N% of assets idle), `exclusion_zones` (no assignments within zone bounds), `max_team_size`
      - Returns `MissionPlan` with `team_assignments: list[TeamAssignment]`, `unassigned_objectives: list[str]` (if constraints prevent full coverage)
      - Emits `MissionDecomposedEvent` to Redpanda `events` topic
    - Method `validate(plan: MissionPlan, assets: list[AssetSnapshot]) -> ValidationResult`:
      - Checks: asset count sufficient, no assignment into exclusion zones, relay assets positioned between scouts and base
      - Returns `ValidationResult(valid: bool, violations: list[str])`
  - REST endpoint `POST /api/v1/missions/{mission_id}/decompose` → runs decomposer, returns plan
  - Write tests: `services/orchestrator/tests/test_decomposer.py`

  **Must NOT do**:
  - No LLM calls in decomposer (that's Phase 6 Copilot intent service)
  - No complex optimization — greedy geographic proximity only
  - No cross-service calls to sim-engine during decomposition (use seed snapshot)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Multi-constraint planning logic + Redpanda event publishing + REST API
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 5 (with T23, T24, T25)
  - **Blocks**: T26 (Copilot intent service sends structured plan to decomposer)
  - **Blocked By**: T18, T19 (Phase 4 gate — team leaders and allocator must exist)

  **References**:

  **Pattern References**:
  - `services/orchestrator/orchestrator/planning/allocator.py` (T19) — allocation pattern to reuse
  - `services/sim-engine/sim/producers/telemetry_producer.py` (T13) — aiokafka producer pattern

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `Mission`, `Team`, `Constraint`, `MissionPlan`, `TeamAssignment`, `ValidationResult`
  - `packages/shared-types/src/events.py` — `MissionDecomposedEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_decomposer.py` → PASS
  - [ ] `curl -X POST http://localhost:8001/api/v1/missions/seed-001/decompose` → JSON `MissionPlan`

  **QA Scenarios**:
  ```
  Scenario: Decompose mission into 3 team assignments
    Tool: Bash (curl)
    Preconditions: docker compose up -d, seed data loaded (T11), mission seed-001 exists
    Steps:
      1. Run: curl -sf -X POST http://localhost:8001/api/v1/missions/seed-001/decompose \
           -H "Content-Type: application/json" | python3 -c "
  import sys,json
  d=json.load(sys.stdin)
  assert 'team_assignments' in d, 'Missing team_assignments'
  assert len(d['team_assignments']) == 3, f'Expected 3, got {len(d[\"team_assignments\"])}'
  print('Decompose OK')"
      2. Verify: prints "Decompose OK"
    Expected Result: 3 team assignments returned
    Failure Indicators: HTTP error, missing field, wrong count
    Evidence: .sisyphus/evidence/task-22-decompose.txt

  Scenario: Exclusion zone constraint prevents assignment
    Tool: Bash (python3 unit)
    Steps:
      1. Run python3 test with objective inside exclusion zone bounds
      2. Assert: objective appears in `unassigned_objectives`
    Expected Result: constrained objective excluded from assignments
    Evidence: .sisyphus/evidence/task-22-exclusion-zone.txt
  ```

  **Commit**: YES (group with Phase 5)

---

- [ ] 23. Fleet Constraint Enforcer

  **What to do**:
  - In `services/orchestrator/orchestrator/planning/constraints.py`: implement `FleetConstraintEnforcer` class
    - Method `check_reserve(allocation: dict[str, list[str]], total_assets: int, min_reserve_pct: float) -> ConstraintResult`:
      - Returns `ConstraintResult(satisfied: bool, reserve_count: int, required: int)`
    - Method `check_zone_violations(assignments: list[TeamAssignment], zones: list[ExclusionZone]) -> list[ZoneViolation]`:
      - Returns list of violations: `{ team_id, asset_id, zone_id, pos }`
    - Method `check_relay_coverage(teams: list[Team], allocation: dict) -> list[str]`:
      - Returns team IDs where relay asset is missing or out of position (distance > 30 cells from base)
    - Enforcer is called by `MissionDecomposer.validate()` (T22) — inject as dependency
  - REST endpoint `GET /api/v1/constraints/status` → returns current constraint satisfaction for active mission
  - Write tests: `services/orchestrator/tests/test_constraints.py`

  **Must NOT do**:
  - No real-time constraint monitoring per tick (checked at plan time only)
  - No constraint relaxation — hard pass/fail only

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Pure validation logic, no I/O or external calls
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 5 (with T22, T24, T25)
  - **Blocks**: T22 (used by decomposer — but since parallel, decomposer should stub interface first)
  - **Blocked By**: T18 (Phase 4 gate)

  **References**:

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `ExclusionZone`, `ConstraintResult`, `ZoneViolation`, `Constraint`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_constraints.py` → PASS

  **QA Scenarios**:
  ```
  Scenario: Reserve constraint satisfied with 30 idle assets out of 100
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  from orchestrator.planning.constraints import FleetConstraintEnforcer
  fce = FleetConstraintEnforcer()
  alloc = {'t1': list(range(35)), 't2': list(range(35))}  # 70 assigned, 30 reserve
  result = fce.check_reserve(alloc, total_assets=100, min_reserve_pct=0.25)
  assert result.satisfied, f'Should be satisfied: {result}'
  assert result.reserve_count == 30
  print('Reserve OK')"
    Expected Result: prints "Reserve OK"
    Evidence: .sisyphus/evidence/task-23-reserve.txt

  Scenario: Zone violation detected
    Tool: Bash (python3 unit)
    Steps:
      1. Create assignment with asset position inside ExclusionZone bounds
      2. Call check_zone_violations
      3. Assert: 1 violation returned with correct zone_id
    Expected Result: violation list length = 1
    Evidence: .sisyphus/evidence/task-23-zone-violation.txt
  ```

  **Commit**: YES (group with Phase 5)

---

- [ ] 24. Commander Loop

  **What to do**:
  - In `services/orchestrator/orchestrator/commander.py`: implement `CommanderLoop` class — the top-level mission orchestration loop
    - `start()`: async task that runs every 5 seconds (commander tick = 5× slower than sim tick)
    - Each commander tick:
      1. Fetch current `SimState` via `GET /api/v1/sim/status` (sim-engine REST)
      2. Call `MissionDecomposer.validate()` on current allocation
      3. If validation fails OR any `ReplanDecision.priority == 'high'`: call `decompose()` and push new `TeamAssignment` events
      4. Check mission completion: if all objectives have `status == 'complete'`, emit `MissionCompleteEvent` and stop loop
      5. Emit `CommanderTickEvent` to `events` topic with current plan health snapshot
    - In `services/orchestrator/main.py`: register `CommanderLoop` startup task
  - REST endpoint `GET /api/v1/commander/status` → current loop state + last tick summary
  - Write tests: `services/orchestrator/tests/test_commander.py` (mock sim-engine responses)

  **Must NOT do**:
  - No LLM calls in commander loop (rule-based only; LLM is in Phase 6)
  - No direct sim-engine DB access — only via REST API

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Async loop orchestrating multiple components + Redpanda publishing + REST integration
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 5 (with T22, T23, T25)
  - **Blocks**: T26 (Copilot intent service triggers commander to start a new mission)
  - **Blocked By**: T22 (decomposer must exist), T23 (constraint enforcer used by decomposer)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/loop.py` (T13) — async tick loop pattern (`asyncio.sleep(1)` interval)
  - `services/orchestrator/orchestrator/planning/decomposer.py` (T22) — inject into loop

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `CommanderTickEvent`, `MissionCompleteEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/orchestrator/tests/test_commander.py` → PASS
  - [ ] `curl http://localhost:8001/api/v1/commander/status` → `{ "running": true, "tick": N }`

  **QA Scenarios**:
  ```
  Scenario: Commander loop runs and emits tick events
    Tool: Bash (curl)
    Preconditions: docker compose up -d, mission seed-001 decomposed
    Steps:
      1. Run: sleep 6 && curl -sf http://localhost:8001/api/v1/commander/status | python3 -c "
  import sys,json; d=json.load(sys.stdin); assert d['running'] and d['tick']>=1; print(f'Commander tick={d[\"tick\"]}')"
    Expected Result: prints "Commander tick=N" with N≥1
    Failure Indicators: not running, tick=0
    Evidence: .sisyphus/evidence/task-24-commander-tick.txt

  Scenario: Commander triggers replan on high-priority replan decision
    Tool: Bash (python3 mock test)
    Steps:
      1. Inject mock SimState with avg battery=0.19
      2. Run one commander tick
      3. Assert: decomposer was called (monkeypatch/spy)
      4. Assert: ReplanEvent emitted to Redpanda (check mock producer)
    Expected Result: decomposer called, event emitted
    Evidence: .sisyphus/evidence/task-24-replan-trigger.txt
  ```

  **Commit**: YES (group with Phase 5)

---

- [ ] 25. Mission Planning UI Panel

  **What to do**:
  - In `apps/web/src/components/PlanningPanel.tsx`: operator-facing mission planning panel
    - Section 1 — Intent Input: textarea for free-text mission intent, "Parse Intent" button (triggers T28 endpoint), loading spinner
    - Section 2 — Mission Plan Summary: read-only display of current `MissionPlan` (objectives, team assignments, constraint status); sourced from `GET /api/v1/commander/status`
    - Section 3 — Override Controls: dropdown to select team, button "Force Replan", confirm dialog; calls `POST /api/v1/commander/replan`
    - Real-time constraint badges: green/amber/red chips for reserve %, zone violations, relay coverage
    - Wire into panel slot 3 in 8-panel layout
  - In `apps/web/src/stores/planningStore.ts`: Zustand store for `missionPlan`, `intentLoading`, `constraintStatus`
  - In `apps/web/src/api/planningApi.ts`: typed fetch wrappers for `GET /api/v1/commander/status` and `POST /api/v1/commander/replan`

  **Must NOT do**:
  - No drag-and-drop assignment editing — read + override button only
  - No live polling faster than 5s interval (matches commander tick rate)
  - No UI panel before its backing API exists (commander status endpoint must be live — T24)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: React form + live status panel + Zustand + fetch API wrappers
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 5 (with T22, T23, T24)
  - **Blocks**: T28 (intent input in this panel triggers Copilot intent parsing — wired in Phase 6)
  - **Blocked By**: T21 (team filter state from T21 used here), T24 (commander status API)

  **References**:

  **Pattern References**:
  - `apps/web/src/stores/simStore.ts` (T17) — Zustand store pattern to mirror
  - `apps/web/src/components/TeamPanel.tsx` (T21) — panel slot wiring pattern

  **Acceptance Criteria**:
  - [ ] Planning panel renders with intent textarea, plan summary, constraint badges

  **QA Scenarios**:
  ```
  Scenario: Planning panel renders with mission plan summary
    Tool: Playwright
    Preconditions: Full stack running, mission seed-001 active
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for `[data-testid="planning-panel"]` timeout 10s
      3. Assert: `[data-testid="intent-textarea"]` exists
      4. Assert: `[data-testid="constraint-badge"]` count ≥ 1
      5. Screenshot panel
    Expected Result: panel with textarea and badges visible
    Evidence: .sisyphus/evidence/task-25-planning-panel.png

  Scenario: Force replan button triggers API call
    Tool: Playwright
    Steps:
      1. Navigate to http://localhost:5173
      2. Click `[data-testid="force-replan-btn"]`
      3. Wait for confirm dialog `[data-testid="confirm-dialog"]`
      4. Click confirm
      5. Assert: network request to POST /api/v1/commander/replan observed (Playwright network intercept)
    Expected Result: POST request fired after confirm
    Evidence: .sisyphus/evidence/task-25-force-replan.png
  ```

  **Commit**: YES (group with Phase 5)

---

## Phase 6 — Copilot Intent Service

> **Phase Gate**: Phase 5 must be fully complete before Phase 6 begins.
> Tasks T26–T29 can run in parallel within this phase.

- [ ] 26. LLMProvider Interface + MockLLMProvider

  **What to do**:
  - In `services/copilot-intent/intent/providers/base.py`: define `LLMProvider` abstract base class
    - Abstract method `async parse_intent(text: str, context: MissionContext) -> StructuredIntent`
    - Abstract method `async generate_explanation(event: DomainEvent, context: MissionContext) -> Explanation`
    - `MissionContext`: `{ mission_id, active_teams, asset_count, current_tick, active_constraints }`
    - `StructuredIntent`: `{ objectives: list[ObjectiveSpec], constraints: list[ConstraintSpec], priority: str, confidence: float }`
    - `Explanation`: `{ event_id, text: str, decision_rationale: str, alternatives_considered: list[str] }`
  - In `services/copilot-intent/intent/providers/mock_provider.py`: implement `MockLLMProvider(LLMProvider)`
    - `parse_intent`: uses regex keyword extraction — search→objective(type=search), relay→objective(type=relay), reserve N%→constraint(min_reserve=N/100); confidence always 0.95
    - `generate_explanation`: returns template explanation: `"Decision: {event.type} — Rationale: rule-based {event.type} logic triggered by {event.trigger}"`
    - Default provider — used in all phases until T27
  - In `services/copilot-intent/main.py`: register `MockLLMProvider` as default; expose via FastAPI DI
  - Write tests: `services/copilot-intent/tests/test_mock_provider.py`

  **Must NOT do**:
  - No actual Copilot SDK calls in this task (that's T27)
  - No complex NLP — regex keyword matching only for mock

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Interface definition + simple mock, no external calls
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 6 (with T27, T28, T29) — but T27/T28/T29 depend on this interface
  - **Blocks**: T27, T28, T29 (all depend on `LLMProvider` interface)
  - **Blocked By**: T22 (Phase 5 gate — `StructuredIntent` maps to `MissionPlan` format)

  **References**:

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `ObjectiveSpec`, `ConstraintSpec`, `MissionContext`, `Explanation`
  - `packages/shared-types/src/events.py` — `DomainEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/copilot-intent/tests/test_mock_provider.py` → PASS
  - [ ] `curl -X POST http://localhost:8002/api/v1/intent/parse -d '{"text":"Search sector A1"}' ` → `StructuredIntent` JSON

  **QA Scenarios**:
  ```
  Scenario: MockLLMProvider parses search intent
    Tool: Bash (curl)
    Preconditions: docker compose up -d
    Steps:
      1. curl -sf -X POST http://localhost:8002/api/v1/intent/parse \
           -H "Content-Type: application/json" \
           -d '{"text":"Search sector B2-D4, maintain relay, keep 30% reserve"}' \
         | python3 -c "
  import sys,json
  d=json.load(sys.stdin)
  assert any(o['type']=='search' for o in d['objectives'])
  assert any(o['type']=='relay' for o in d['objectives'])
  assert any(c['min_reserve']==0.30 for c in d.get('constraints',[]))
  print('MockLLMProvider OK')"
    Expected Result: prints "MockLLMProvider OK"
    Evidence: .sisyphus/evidence/task-26-mock-provider.txt

  Scenario: generate_explanation returns template text
    Tool: Bash (python3 unit)
    Steps:
      1. Call generate_explanation with a ReplanEvent
      2. Assert returned Explanation.text is non-empty and contains "Rationale"
    Expected Result: template explanation string with "Rationale" present
    Evidence: .sisyphus/evidence/task-26-explanation.txt
  ```

  **Commit**: YES (group with Phase 6)

---

- [ ] 27. GitHub Copilot SDK Integration (CopilotLLMProvider)

  **What to do**:
  - In `services/copilot-intent/intent/providers/copilot_provider.py`: implement `CopilotLLMProvider(LLMProvider)`
    - Import: `from copilot_sdk import CopilotClient` (`pip install github-copilot-sdk`)
    - `__init__`: `self.client = CopilotClient()` — reads `GITHUB_TOKEN` env var automatically
    - `parse_intent(text, context)`:
      - Build system message: `"You are a mission planning assistant for a simulation sandbox. Given operator intent text, return a JSON StructuredIntent object with fields: objectives (list of {type, sector, priority}), constraints (list of {type, value}), confidence (float 0-1). Respond with valid JSON only."`
      - Build user message: `f"Mission context: {context.model_dump_json()}\n\nOperator intent: {text}"`
      - Call: `response = await self.client.complete(messages=[system_msg, user_msg])`
      - Parse response text as JSON → `StructuredIntent`; on JSON parse error: fall back to `MockLLMProvider.parse_intent()`
      - Emit `IntentParsedEvent` to `explanations` topic with raw response + parsed result
    - `generate_explanation(event, context)`:
      - Prompt: `"Explain this simulation event in plain language for an operator: {event.model_dump_json()}. Context: {context.model_dump_json()}. Return JSON: {text, decision_rationale, alternatives_considered}"`
      - Fall back to mock on any SDK error
  - In `services/copilot-intent/main.py`: check `USE_COPILOT_SDK` env var; if `true`, inject `CopilotLLMProvider`; else keep `MockLLMProvider`
  - Add `github-copilot-sdk` to `services/copilot-intent/requirements.txt`
  - Write tests (mocked SDK): `services/copilot-intent/tests/test_copilot_provider.py` — mock `CopilotClient.complete` to return fixture JSON

  **Must NOT do**:
  - No direct calls to OpenAI/Anthropic APIs — only via Copilot SDK
  - No storing raw LLM response text to SQLite — only structured `Explanation` objects
  - No crash if SDK unavailable — always fall back to mock

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: External SDK integration + error handling + async streaming fallback logic
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 6 (with T26 must complete first; T28, T29 parallel)
  - **Blocks**: T28 (intent parsing endpoint wires to either mock or Copilot provider)
  - **Blocked By**: T26 (`LLMProvider` interface must exist)

  **References**:

  **External References**:
  - GitHub Copilot SDK Python: `https://github.com/github/copilot-sdk` — `CopilotClient` API, `complete()` method, env var config
  - Copilot SDK v0.2.0 (public preview): `@define_tool` decorator, session management, streaming

  **Pattern References**:
  - `services/copilot-intent/intent/providers/mock_provider.py` (T26) — same interface to implement
  - `services/copilot-intent/main.py` (T6) — DI registration pattern

  **Acceptance Criteria**:
  - [ ] `pytest services/copilot-intent/tests/test_copilot_provider.py` → PASS (mocked SDK)
  - [ ] `USE_COPILOT_SDK=true` env var → provider switches to `CopilotLLMProvider`
  - [ ] SDK failure → falls back to mock (no 500 error returned)

  **QA Scenarios**:
  ```
  Scenario: CopilotLLMProvider falls back to mock on SDK error
    Tool: Bash (python3 unit)
    Preconditions: GITHUB_TOKEN unset or invalid
    Steps:
      1. Run: python3 -c "
  import asyncio, os
  os.environ['USE_COPILOT_SDK'] = 'true'
  os.environ['GITHUB_TOKEN'] = 'invalid-token'
  from intent.providers.copilot_provider import CopilotLLMProvider
  from intent.providers.mock_provider import MockLLMProvider
  from shared_types.domain import MissionContext
  ctx = MissionContext(mission_id='m1', active_teams=[], asset_count=30, current_tick=0, active_constraints=[])
  provider = CopilotLLMProvider(fallback=MockLLMProvider())
  result = asyncio.run(provider.parse_intent('Search sector B2', ctx))
  assert result.confidence > 0, 'Fallback should return valid result'
  print('Fallback OK')"
    Expected Result: prints "Fallback OK" (no exception)
    Failure Indicators: exception raised, confidence=0
    Evidence: .sisyphus/evidence/task-27-fallback.txt

  Scenario: Mocked SDK returns structured intent
    Tool: Bash (pytest)
    Steps:
      1. pytest services/copilot-intent/tests/test_copilot_provider.py -v
      2. Verify: all tests pass including mock SDK fixture test
    Expected Result: all tests green
    Evidence: .sisyphus/evidence/task-27-mock-sdk.txt
  ```

  **Commit**: YES (group with Phase 6)

---

- [ ] 28. Intent Parsing REST Endpoint

  **What to do**:
  - In `services/copilot-intent/intent/api/v1/intent.py`: implement REST endpoints
    - `POST /api/v1/intent/parse`: body `{ text: str, mission_id: str? }` → calls `LLMProvider.parse_intent()` → returns `StructuredIntent`; then auto-calls `POST /api/v1/missions/{id}/decompose` on orchestrator service (HTTP); returns combined `{ structured_intent, mission_plan }` response
    - `GET /api/v1/intent/history`: returns last 20 parsed intents from SQLite `explanations` table, paginated `?page=1&size=20`
    - `POST /api/v1/intent/explain`: body `{ event_id: str }` → fetches event from `events` topic by offset, calls `LLMProvider.generate_explanation()` → stores `Explanation` in SQLite → publishes to `explanations` topic → returns `Explanation`
  - In `services/copilot-intent/intent/db.py`: SQLite table `explanations` with columns: `id`, `event_id`, `text`, `decision_rationale`, `alternatives_json`, `created_at`
  - Write tests: `services/copilot-intent/tests/test_intent_api.py` (httpx async test client, mocked LLMProvider)

  **Must NOT do**:
  - No synchronous blocking calls to LLM — always `await`
  - No raw LLM text stored — only structured Explanation Pydantic model fields

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: REST endpoints + SQLite + inter-service HTTP call + Redpanda producer
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 6 (parallel with T29, after T26)
  - **Blocks**: T25 (planning panel intent textarea calls this endpoint — already wired in T25 as stub)
  - **Blocked By**: T26 (LLMProvider interface), T27 (CopilotLLMProvider should exist before testing live)

  **References**:

  **Pattern References**:
  - `services/orchestrator/orchestrator/api/v1/allocation.py` (T19) — FastAPI router pattern
  - `services/copilot-intent/intent/providers/base.py` (T26) — `LLMProvider` DI injection

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `StructuredIntent`, `Explanation`, `MissionContext`
  - `packages/shared-types/src/events.py` — `IntentParsedEvent`, `ExplanationGeneratedEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/copilot-intent/tests/test_intent_api.py` → PASS
  - [ ] `curl -X POST http://localhost:8002/api/v1/intent/parse -d '{"text":"Search sector A"}' ` → `{ structured_intent, mission_plan }`

  **QA Scenarios**:
  ```
  Scenario: Parse intent end-to-end (mock provider → orchestrator)
    Tool: Bash (curl)
    Preconditions: docker compose up -d, orchestrator running
    Steps:
      1. curl -sf -X POST http://localhost:8002/api/v1/intent/parse \
           -H "Content-Type: application/json" \
           -d '{"text":"Search sector B2-D4, maintain relay, keep 30% reserve", "mission_id":"seed-001"}' \
         | python3 -c "
  import sys,json
  d=json.load(sys.stdin)
  assert 'structured_intent' in d and 'mission_plan' in d
  assert d['structured_intent']['confidence'] > 0
  print('Intent parse E2E OK')"
    Expected Result: prints "Intent parse E2E OK"
    Evidence: .sisyphus/evidence/task-28-intent-e2e.txt

  Scenario: Intent history stored and retrievable
    Tool: Bash (curl)
    Steps:
      1. POST /api/v1/intent/parse twice
      2. GET /api/v1/intent/history
      3. Assert: response array length ≥ 2, each item has `text` and `created_at`
    Expected Result: history returns at least 2 entries
    Evidence: .sisyphus/evidence/task-28-history.txt
  ```

  **Commit**: YES (group with Phase 6)

---

- [ ] 29. Explainability Panel

  **What to do**:
  - In `apps/web/src/components/ExplainabilityPanel.tsx`: operator-facing explanation viewer
    - Subscribe to `explanations` Redpanda topic via WebSocket bridge (add `/ws/explanations` endpoint to copilot-intent service, same pattern as T17)
    - Event feed: scrollable list of `ExplanationCard` components; each card shows: event type badge, timestamp, explanation text, decision rationale (expandable), alternatives considered (collapsed list)
    - Click map asset → auto-filter feed to that asset's events
    - "Request Explanation" button on each event card → calls `POST /api/v1/intent/explain` (T28) → appends to feed
    - Wire into panel slot 4 in 8-panel layout
  - In `services/copilot-intent/intent/ws/bridge.py`: add `/ws/explanations` WebSocket endpoint broadcasting `ExplanationGeneratedEvent` messages
  - In `apps/web/src/stores/explainStore.ts`: Zustand store for explanation feed; `explanations: Explanation[]`, `filter: string | null`

  **Must NOT do**:
  - No inline LLM call from frontend — always via `POST /api/v1/intent/explain` REST
  - No rendering markdown in explanation text (plain text only)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: React event feed + WebSocket consumer + Zustand + card components
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 6 (parallel with T28, after T26)
  - **Blocks**: None (Phase 6 terminal UI task)
  - **Blocked By**: T26, T28

  **References**:

  **Pattern References**:
  - `apps/web/src/stores/simStore.ts` (T17) — WebSocket store pattern
  - `services/sim-engine/sim/ws/bridge.py` (T17) — WS bridge pattern to replicate in copilot-intent

  **API/Type References**:
  - `packages/shared-types/src/index.ts` — `Explanation`, `ExplanationGeneratedEvent` TypeScript types

  **Acceptance Criteria**:
  - [ ] Explainability panel renders in browser with explanation feed

  **QA Scenarios**:
  ```
  Scenario: Explanation panel shows entries after intent parse
    Tool: Playwright
    Preconditions: Full stack running, POST /api/v1/intent/parse called once
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for `[data-testid="explain-panel"]` timeout 10s
      3. Trigger: fill `[data-testid="intent-textarea"]` with "Search sector B2"
      4. Click `[data-testid="parse-intent-btn"]`
      5. Wait for `[data-testid="explanation-card"]` to appear (timeout 8s)
      6. Assert: ≥1 explanation card visible with non-empty text
      7. Screenshot
    Expected Result: ≥1 ExplanationCard appears in feed
    Failure Indicators: panel empty after 8s, no card
    Evidence: .sisyphus/evidence/task-29-explain-panel.png

  Scenario: Expanding decision rationale works
    Tool: Playwright
    Steps:
      1. Wait for first explanation-card
      2. Click `[data-testid="rationale-expand-btn"]` on first card
      3. Assert: `[data-testid="rationale-content"]` becomes visible
    Expected Result: rationale section expands
    Evidence: .sisyphus/evidence/task-29-rationale-expand.png
  ```

  **Commit**: YES (group with Phase 6)

---

## Phase 7 — Contested Environment

> **Phase Gate**: Phase 6 must be fully complete before Phase 7 begins.
> Tasks T30–T33 can run in parallel within this phase.

- [ ] 30. Signal Degradation Zones

  **What to do**:
  - In `services/sim-engine/sim/world/degradation_zones.py`: implement `DegradationZoneManager` class
    - Stores list of `SignalDegradationZone`: `{ id, bounds: Rect, degradation: float, active: bool }`
    - Method `get_degradation(pos: tuple[int,int]) -> float`: returns degradation float (0.0–1.0) for position; max degradation if inside multiple zones; 0.0 if outside all
    - Method `activate(zone_id: str)` / `deactivate(zone_id: str)`: toggle zone
    - Loaded from seed data (T11 creates 2 zones by default)
  - In simulation tick loop (T13): after each asset tick, call `zone_manager.get_degradation(agent.pos)` and pass result to `agent.comms.apply_zone()`; if degradation changed state, emit `DegradationEvent` to `alerts` topic
  - REST endpoints on sim-engine: `GET /api/v1/zones` (list), `POST /api/v1/zones/{id}/activate`, `POST /api/v1/zones/{id}/deactivate`
  - Write tests: `services/sim-engine/tests/test_degradation_zones.py`

  **Must NOT do**:
  - No gradual zone boundaries (hard rectangular bounds only)
  - No zone movement or dynamic shape changes

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Simple geometric lookup + REST endpoints
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 7 (with T31, T32, T33)
  - **Blocks**: T33 (autonomous fallback reacts to degradation events)
  - **Blocked By**: T17 (Phase 6 gate)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/world/theater.py` (T12) — Rect/bounds pattern, coordinate system
  - `services/sim-engine/sim/models/comms.py` (T15) — `apply_zone()` method to call

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `SignalDegradationZone`, `DegradationEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_degradation_zones.py` → PASS
  - [ ] `curl -X POST http://localhost:8000/api/v1/zones/zone-1/activate` → 200 OK
  - [ ] Asset entering zone shows comms quality drop in WS stream

  **QA Scenarios**:
  ```
  Scenario: Zone activation degrades asset comms quality
    Tool: Bash (curl + python3)
    Preconditions: docker compose up -d, sim running, asset 'a1' at (25,25), zone-1 covers (20,20)-(35,35)
    Steps:
      1. curl -sf http://localhost:8000/api/v1/sim/assets/a1 → record initial comms_quality
      2. curl -sf -X POST http://localhost:8000/api/v1/zones/zone-1/activate
      3. sleep 3 (wait 3 ticks)
      4. curl -sf http://localhost:8000/api/v1/sim/assets/a1 | python3 -c "
  import sys,json; d=json.load(sys.stdin)
  assert d['comms_quality'] < 0.9, f'Expected degraded comms, got {d[\"comms_quality\"]}'
  print(f'Degradation OK: comms={d[\"comms_quality\"]:.2f}')"
    Expected Result: comms_quality reduced from 1.0 after zone activation
    Evidence: .sisyphus/evidence/task-30-zone-degrade.txt

  Scenario: Asset outside zone not degraded
    Tool: Bash (python3 unit)
    Steps:
      1. Create zone covering (0,0)-(10,10), check asset at (50,50)
      2. Assert: get_degradation returns 0.0
    Expected Result: 0.0 degradation for outside position
    Evidence: .sisyphus/evidence/task-30-zone-outside.txt
  ```

  **Commit**: YES (group with Phase 7)

---

- [ ] 31. Packet Loss Simulation

  **What to do**:
  - In `services/sim-engine/sim/network/packet_loss.py`: implement `PacketLossSimulator` class
    - Method `should_drop(comms_quality: float, rng: random.Random) -> bool`:
      - Drop probability = `max(0.0, 1.0 - comms_quality) ** 2` (quadratic — low quality causes high loss)
      - Returns `True` (drop packet) or `False` (deliver)
    - Method `apply_to_commands(commands: list[AssetCommand], asset_snapshots: list[AssetSnapshot], rng: random.Random) -> list[AssetCommand]`:
      - For each command, look up asset comms quality; probabilistically drop command
      - Dropped commands emit `PacketDroppedEvent` to `alerts` topic
  - Integrate into sim tick loop: wrap `commands` consumer in `PacketLossSimulator.apply_to_commands()` before delivering to `AssetAgent`
  - In sim-engine `GET /api/v1/sim/stats`: add `packets_sent`, `packets_dropped`, `drop_rate_pct` fields
  - Write tests: `services/sim-engine/tests/test_packet_loss.py`

  **Must NOT do**:
  - No TCP/IP simulation — abstract probability model only
  - No variable latency — only drop/deliver binary outcome

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Stochastic filter + integration into existing loop, small surface area
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 7 (with T30, T32, T33)
  - **Blocks**: T33 (fallback logic reacts to lost commands)
  - **Blocked By**: Phase 6 gate

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/models/sensor.py` (T16) — seeded RNG pattern
  - `services/sim-engine/sim/loop.py` (T13) — command delivery integration point

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `PacketDroppedEvent`, `AssetCommand`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_packet_loss.py` → PASS
  - [ ] `curl http://localhost:8000/api/v1/sim/stats` → includes `drop_rate_pct` field

  **QA Scenarios**:
  ```
  Scenario: High packet loss at low comms quality
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  import random
  from sim.network.packet_loss import PacketLossSimulator
  rng = random.Random(42)
  pls = PacketLossSimulator()
  drops = sum(1 for _ in range(1000) if pls.should_drop(comms_quality=0.1, rng=rng))
  assert drops > 700, f'Expected >700 drops at quality=0.1, got {drops}'
  print(f'Drop rate at 0.1 quality: {drops}/1000')"
    Expected Result: >700 drops (quadratic model: (1-0.1)^2 = 0.81 prob)
    Evidence: .sisyphus/evidence/task-31-packet-loss.txt

  Scenario: Zero drops at full comms quality
    Tool: Bash (python3 unit)
    Steps:
      1. Run 1000 trials at comms_quality=1.0
      2. Assert: drops == 0
    Expected Result: 0 drops
    Evidence: .sisyphus/evidence/task-31-no-drops.txt
  ```

  **Commit**: YES (group with Phase 7)

---

- [ ] 32. GPS Drift Model

  **What to do**:
  - In `services/sim-engine/sim/models/gps.py`: implement `GPSModel` class
    - Fields: `drift_active: bool = False`, `drift_magnitude: float = 0.0`
    - Method `apply_drift(pos: tuple[int,int], comms_quality: float, rng: random.Random) -> tuple[int,int]`:
      - If `comms_quality < 0.5`: add Gaussian noise `N(0, drift_magnitude * (1 - comms_quality))` to each coordinate; clamp to 0–99
      - `drift_magnitude` scales with time since last good comms (increments 0.1/tick when lost_link, resets when restored)
      - Returns drifted position (for telemetry reporting — internal actual position is unchanged)
    - Method `reset()`: resets drift accumulation to 0
  - In `AssetAgent.tick()`: call `gps.apply_drift()` when reporting position in `AssetTelemetryEvent`; internal `self.pos` is always true position; telemetry `reported_pos` may drift
  - `AssetTelemetryEvent` gains `reported_pos: tuple[int,int]` field (may differ from true `pos` during drift)
  - Write tests: `services/sim-engine/tests/test_gps.py`

  **Must NOT do**:
  - No INS/IMU simulation — simple Gaussian drift only
  - No persistent drift to DuckDB (in-memory per-agent only)

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Small math model, single file, well-defined scope
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 7 (with T30, T31, T33)
  - **Blocks**: T33 (fallback uses drift indicator to decide autonomous navigation)
  - **Blocked By**: Phase 6 gate

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/agents/asset_agent.py` (T14) — `AssetAgent.tick()` integration point
  - `services/sim-engine/sim/models/comms.py` (T15) — quality-dependent degradation pattern

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `AssetTelemetryEvent` (add `reported_pos` field)

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_gps.py` → PASS
  - [ ] `AssetTelemetryEvent` has `reported_pos` field in WS stream

  **QA Scenarios**:
  ```
  Scenario: GPS drifts when comms quality is low
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  import random
  from sim.models.gps import GPSModel
  rng = random.Random(99)
  gps = GPSModel()
  gps.drift_magnitude = 2.0
  drifted = gps.apply_drift((50,50), comms_quality=0.2, rng=rng)
  assert drifted != (50,50), f'Expected drift, got same pos'
  print(f'GPS drift OK: true=(50,50) reported={drifted}')"
    Expected Result: prints drifted position ≠ (50,50)
    Evidence: .sisyphus/evidence/task-32-gps-drift.txt

  Scenario: No drift at full quality
    Tool: Bash (python3 unit)
    Steps:
      1. Call apply_drift with comms_quality=1.0 100 times
      2. Assert: all returned positions == (50,50)
    Expected Result: no drift
    Evidence: .sisyphus/evidence/task-32-no-drift.txt
  ```

  **Commit**: YES (group with Phase 7)

---

- [ ] 33. Autonomous Fallback Behavior

  **What to do**:
  - In `services/sim-engine/sim/agents/fallback.py`: implement `FallbackController` class
    - Method `should_activate(agent: AssetAgent) -> bool`: returns True if `agent.state == 'lost_link'` OR `gps.drift_magnitude > 1.5` OR consecutive dropped commands > 3
    - Method `execute(agent: AssetAgent)`: activates fallback — sets agent to `lost_link` state, clears waypoint queue, begins `orbit_in_place` behaviour (agent circles last known position at radius 3 cells), resets to `idle` after 30 ticks if no command received
  - In `AssetAgent.tick()`: after processing commands, call `FallbackController.should_activate()`; if True, call `FallbackController.execute()`; emit `FallbackActivatedEvent` to `alerts` topic
  - In `services/copilot-intent`: subscribe to `alerts` topic for `FallbackActivatedEvent` → auto-generate explanation via `LLMProvider.generate_explanation()` and publish to `explanations` topic
  - Write tests: `services/sim-engine/tests/test_fallback.py`

  **Must NOT do**:
  - No complex autonomous recovery — orbit-in-place only
  - No re-routing around obstacles in fallback mode

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: Cross-service event flow (sim → alerts → copilot-intent auto-explanation)
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 7 (with T30, T31, T32) — though depends on T30/T31/T32 for triggers
  - **Blocks**: None (Phase 7 terminal task)
  - **Blocked By**: T30 (degradation zones), T31 (packet loss), T32 (GPS drift)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/agents/asset_agent.py` (T14) — inject FallbackController into tick()
  - `services/sim-engine/sim/producers/telemetry_producer.py` (T13) — alert publishing

  **API/Type References**:
  - `packages/shared-types/src/events.py` — `FallbackActivatedEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_fallback.py` → PASS
  - [ ] Inject degradation zone → asset transitions to `lost_link` → explainability panel shows explanation

  **QA Scenarios**:
  ```
  Scenario: Asset enters fallback on consecutive dropped commands
    Tool: Bash (python3 unit)
    Steps:
      1. Run: python3 -c "
  from sim.agents.asset_agent import AssetAgent
  from sim.agents.fallback import FallbackController
  from shared_types.domain import Asset
  a = Asset(id='a1', name='Scout-1', class_='scout', speed=5.0, range_m=50000, battery_capacity=1.0)
  agent = AssetAgent(a, spawn=(50,50))
  agent.assign_waypoint((70,70))
  fc = FallbackController()
  agent.consecutive_dropped_commands = 4
  assert fc.should_activate(agent), 'Should activate fallback'
  fc.execute(agent)
  assert agent.state == 'lost_link', f'Expected lost_link, got {agent.state}'
  print('Fallback OK')"
    Expected Result: prints "Fallback OK"
    Evidence: .sisyphus/evidence/task-33-fallback-activate.txt

  Scenario: End-to-end — degrade zone → asset fallback → explanation in panel
    Tool: Playwright + Bash
    Preconditions: Full stack running
    Steps:
      1. Bash: curl -X POST http://localhost:8000/api/v1/zones/zone-1/activate
      2. sleep 10 (allow fallback to trigger)
      3. Playwright: navigate http://localhost:5173
      4. Assert: `[data-testid="explanation-card"]` with text containing "fallback" exists
      5. Screenshot
    Expected Result: explanation card appears referencing fallback event
    Evidence: .sisyphus/evidence/task-33-e2e-fallback.png
  ```

  **Commit**: YES (group with Phase 7)

---

## Phase 8 — Replay + Metrics

> **Phase Gate**: Phase 7 must be fully complete before Phase 8 begins.
> Tasks T34–T38 can run in parallel within this phase.

- [ ] 34. Event Log Writer

  **What to do**:
  - In `services/sim-engine/sim/replay/event_writer.py`: implement `EventLogWriter` class
    - On every sim tick: write a `ReplayFrame` to DuckDB: `{ frame_id, mission_id, tick, seed, asset_states_json, events_json, timestamp }`
    - `asset_states_json`: snapshot of all `AssetSnapshot` objects serialized as JSON string
    - `events_json`: all `DomainEvent` objects emitted this tick, serialized as JSON array string
    - Use DuckDB connection from `sim/db/duckdb_writer.py` (T10)
    - Only `EventLogWriter` writes to DuckDB — no other component writes to it (enforces T10's guardrail)
  - In `services/sim-engine/main.py`: instantiate `EventLogWriter` and inject into tick loop
  - REST endpoint: `GET /api/v1/replay/frames?mission_id=X&from_tick=0&to_tick=100` → returns paginated list of `ReplayFrame` summaries (no full JSON blobs — just metadata + tick)
  - Write tests: `services/sim-engine/tests/test_event_writer.py`

  **Must NOT do**:
  - No writes to DuckDB from orchestrator or copilot-intent services — sim-engine only
  - No raw Redpanda message bytes stored — only structured domain objects
  - No `asset_states_json` exceeding 64KB per frame (50 assets × ~1KB each = ~50KB max)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: DuckDB write integration + tick loop coupling + REST pagination
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 8 (with T35, T36, T37, T38)
  - **Blocks**: T35 (replay engine reads from this writer's frames)
  - **Blocked By**: T10 (DuckDB schema), Phase 7 gate

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/db/duckdb_writer.py` (T10) — DuckDB connection + write pattern
  - `services/sim-engine/sim/loop.py` (T13) — inject writer into tick loop

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `ReplayFrame`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_event_writer.py` → PASS
  - [ ] After 10 sim ticks: `curl http://localhost:8000/api/v1/replay/frames?mission_id=seed-001` → ≥10 frame records

  **QA Scenarios**:
  ```
  Scenario: Replay frames written every tick
    Tool: Bash (curl)
    Preconditions: docker compose up -d, sim running for ≥10s
    Steps:
      1. Run: sleep 12 && curl -sf "http://localhost:8000/api/v1/replay/frames?mission_id=seed-001&from_tick=0&to_tick=20" | python3 -c "
  import sys,json
  frames=json.load(sys.stdin)
  assert len(frames) >= 10, f'Expected >=10 frames, got {len(frames)}'
  ticks = [f['tick'] for f in frames]
  assert ticks == sorted(ticks), 'Frames should be in tick order'
  print(f'EventLog OK: {len(frames)} frames')"
    Expected Result: ≥10 frames in tick order
    Evidence: .sisyphus/evidence/task-34-event-log.txt

  Scenario: DuckDB only written by sim-engine (no other service writes)
    Tool: Bash (grep)
    Steps:
      1. grep -r "duckdb" services/orchestrator services/copilot-intent
      2. Assert: no DuckDB import found in those services
    Expected Result: 0 matches — DuckDB isolated to sim-engine
    Evidence: .sisyphus/evidence/task-34-duckdb-isolation.txt
  ```

  **Commit**: YES (group with Phase 8)

---

- [ ] 35. Deterministic Replay Engine

  **What to do**:
  - In `services/sim-engine/sim/replay/replay_engine.py`: implement `ReplayEngine` class
    - Method `run(mission_id: str, speed: float = 1.0, seed: int | None = None) -> ReplaySession`:
      - Reads all `ReplayFrame` records for `mission_id` from DuckDB in tick order
      - Reconstructs `AssetAgent` states from `asset_states_json` at each frame
      - Verifies determinism: re-simulate from frame 0 using original `seed`; compare re-simulated asset positions at tick N against stored `asset_states_json`; if any position deviates by >0 cells: emit `DeterminismViolationEvent`
      - Emits `ReplayTickEvent` to WS clients at `1.0 / speed` Hz (speed=10 → 10 Hz playback)
      - Returns `ReplaySession(session_id, mission_id, total_frames, deterministic: bool)`
    - Method `pause(session_id)` / `resume(session_id)` / `seek(session_id, tick: int)`
  - REST endpoints: `POST /api/v1/replay/run`, `POST /api/v1/replay/{session_id}/pause`, `POST /api/v1/replay/{session_id}/seek`
  - In WS bridge (T17): add `ReplayTickEvent` broadcast alongside live sim ticks
  - Write tests: `services/sim-engine/tests/test_replay_engine.py`

  **Must NOT do**:
  - No re-execution of LLM calls during replay — use stored explanation events
  - No replay of real-world assets — simulation frames only

  **Recommended Agent Profile**:
  - **Category**: `deep`
    - Reason: Determinism verification is subtle, requires careful DuckDB read + re-sim logic
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 8 (with T34, T36, T37, T38)
  - **Blocks**: T37 (replay UI panel controls this engine)
  - **Blocked By**: T34 (event log must exist to replay from)

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/loop.py` (T13) — tick loop pattern to replicate for replay
  - `services/sim-engine/sim/db/duckdb_writer.py` (T10) — DuckDB read pattern (SELECT query)

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `ReplayFrame`, `ReplaySession`
  - `packages/shared-types/src/events.py` — `ReplayTickEvent`, `DeterminismViolationEvent`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_replay_engine.py` → PASS
  - [ ] `curl -X POST http://localhost:8000/api/v1/replay/run -d '{"mission_id":"seed-001","speed":10}'` → `{ "deterministic": true }`

  **QA Scenarios**:
  ```
  Scenario: Replay run returns deterministic=true for seed mission
    Tool: Bash (curl)
    Preconditions: sim ran for ≥30 ticks, frames written to DuckDB
    Steps:
      1. curl -sf -X POST http://localhost:8000/api/v1/replay/run \
           -H "Content-Type: application/json" \
           -d '{"mission_id":"seed-001","speed":10}' \
         | python3 -c "
  import sys,json
  d=json.load(sys.stdin)
  assert d['deterministic'] == True, f'Not deterministic: {d}'
  print('Replay deterministic OK')"
    Expected Result: prints "Replay deterministic OK"
    Failure Indicators: deterministic=False, DeterminismViolationEvent in alerts
    Evidence: .sisyphus/evidence/task-35-replay-deterministic.txt

  Scenario: Seek jumps to correct frame
    Tool: Bash (curl)
    Steps:
      1. POST /api/v1/replay/run → get session_id
      2. POST /api/v1/replay/{session_id}/seek body={tick: 50}
      3. GET /api/v1/sim/replay/{session_id}/status → assert current_tick == 50
    Expected Result: seek lands on tick 50
    Evidence: .sisyphus/evidence/task-35-replay-seek.txt
  ```

  **Commit**: YES (group with Phase 8)

---

- [ ] 36. Metrics Dashboard

  **What to do**:
  - In `services/sim-engine/sim/metrics/calculator.py`: implement `MetricsCalculator` class using DuckDB queries
    - `mission_kpis(mission_id: str) -> MissionKPIs`: queries DuckDB replay frames — computes: duration (ticks), objectives_completed (count), assets_lost (state=emergency_land), avg_battery_at_completion, total_fallback_events, avg_comms_quality_over_time
    - `comms_quality_timeseries(mission_id: str) -> list[{tick, avg_quality}]`: per-tick average comms quality from replay frames
    - `asset_survival_curve(mission_id: str) -> list[{tick, active_count}]`: per-tick count of non-emergency_land assets
  - REST endpoint: `GET /api/v1/metrics/{mission_id}` → returns `{ kpis: MissionKPIs, comms_ts: [...], survival_curve: [...] }`
  - Write tests: `services/sim-engine/tests/test_metrics.py` (with fixture DuckDB data)

  **Must NOT do**:
  - No real-time per-tick metrics updates to frontend (pull on demand only)
  - No ML anomaly detection — simple aggregation queries only

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
    - Reason: DuckDB analytical queries + derived metrics + REST response shaping
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 8 (with T34, T35, T37, T38)
  - **Blocks**: T38 (metrics panel renders this data)
  - **Blocked By**: T34 (event log must have data), Phase 7 gate

  **References**:

  **Pattern References**:
  - `services/sim-engine/sim/db/duckdb_writer.py` (T10) — DuckDB connection/query pattern

  **API/Type References**:
  - `packages/shared-types/src/domain.py` — `MissionKPIs`, `ReplayFrame`

  **Acceptance Criteria**:
  - [ ] `pytest services/sim-engine/tests/test_metrics.py` → PASS
  - [ ] `curl http://localhost:8000/api/v1/metrics/seed-001` → JSON with `kpis`, `comms_ts`, `survival_curve` fields

  **QA Scenarios**:
  ```
  Scenario: Metrics endpoint returns all three sections
    Tool: Bash (curl)
    Preconditions: sim ran for ≥30 ticks
    Steps:
      1. curl -sf http://localhost:8000/api/v1/metrics/seed-001 | python3 -c "
  import sys,json
  d=json.load(sys.stdin)
  assert 'kpis' in d and 'comms_ts' in d and 'survival_curve' in d
  assert len(d['comms_ts']) >= 10, 'Need >=10 data points'
  assert d['kpis']['duration'] > 0
  print(f'Metrics OK duration={d[\"kpis\"][\"duration\"]}')"
    Expected Result: all three sections present with ≥10 timeseries points
    Evidence: .sisyphus/evidence/task-36-metrics.txt

  Scenario: survival_curve always decreasing or flat (no resurrections)
    Tool: Bash (python3)
    Steps:
      1. Fetch survival_curve from metrics endpoint
      2. Assert: for each consecutive pair (a, b), a >= b
    Expected Result: monotonically non-increasing survival curve
    Evidence: .sisyphus/evidence/task-36-survival-monotonic.txt
  ```

  **Commit**: YES (group with Phase 8)

---

- [ ] 37. Replay UI Panel

  **What to do**:
  - In `apps/web/src/components/ReplayPanel.tsx`: replay control panel
    - Mission selector dropdown: list past missions from `GET /api/v1/replay/frames` (distinct mission IDs)
    - Controls: Play/Pause button, speed selector (1×, 5×, 10×), seek slider (range 0–total_frames)
    - Status bar: current tick, total frames, `deterministic: YES/NO` badge
    - On play: calls `POST /api/v1/replay/run` → connects to WS stream → map updates with `ReplayTickEvent` (reuses `simStore.assets` — same WS handler, replay ticks overwrite live ticks during replay mode)
    - On pause/seek: calls respective endpoints
    - Wire into panel slot 5 in 8-panel layout
  - In `apps/web/src/stores/simStore.ts`: add `replayMode: boolean`, `replaySessionId: string | null`; when `replayMode=true`, WS `ReplayTickEvent` updates `assets` instead of live ticks

  **Must NOT do**:
  - No frame-by-frame scrubbing animation — server-controlled playback speed only
  - No simultaneous live sim + replay (entering replay pauses live feed)

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: React controls + slider + Zustand replay mode state + WS stream switching
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 8 (with T34, T35, T36, T38)
  - **Blocks**: None (Phase 8 UI tasks)
  - **Blocked By**: T35 (replay engine must exist)

  **References**:

  **Pattern References**:
  - `apps/web/src/stores/simStore.ts` (T17) — WS handler to extend for replay mode
  - `apps/web/src/components/TacticalMap.tsx` (T17) — map layer to feed replay frames into

  **API/Type References**:
  - `packages/shared-types/src/index.ts` — `ReplayTickEvent`, `ReplaySession` TypeScript types

  **Acceptance Criteria**:
  - [ ] Replay panel renders in browser with mission selector and play controls

  **QA Scenarios**:
  ```
  Scenario: Replay panel plays mission and animates map
    Tool: Playwright
    Preconditions: Full stack, ≥30 replay frames available
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for `[data-testid="replay-panel"]` timeout 10s
      3. Select first option in `[data-testid="mission-selector"]`
      4. Click `[data-testid="replay-play-btn"]`
      5. Wait 3s, then assert `[data-testid="replay-tick-display"]` shows tick > 0
      6. Assert: `[data-testid="replay-mode-badge"]` visible
      7. Screenshot
    Expected Result: tick counter advances, replay mode badge visible
    Failure Indicators: tick stays at 0, no badge
    Evidence: .sisyphus/evidence/task-37-replay-play.png

  Scenario: Pause stops tick advancement
    Tool: Playwright
    Steps:
      1. Start replay (play for 3s)
      2. Click `[data-testid="replay-pause-btn"]`
      3. Record tick value N
      4. Wait 3s
      5. Assert: tick value still N (±1 for in-flight frame)
    Expected Result: tick frozen after pause
    Evidence: .sisyphus/evidence/task-37-replay-pause.png
  ```

  **Commit**: YES (group with Phase 8)

---

- [ ] 38. Metrics Dashboard Panel + Mission Export

  **What to do**:
  - In `apps/web/src/components/MetricsPanel.tsx`: mission analytics panel
    - KPI cards: Duration, Objectives Completed, Assets Lost, Avg Battery at Completion, Fallback Events, Avg Comms Quality
    - D3/Visx line chart: comms quality over time (timeseries from `comms_ts`)
    - D3/Visx area chart: asset survival curve (from `survival_curve`)
    - Mission selector (reuses same dropdown as T37 or shared component)
    - Wire into panel slot 6 in 8-panel layout
  - Export button: `POST /api/v1/replay/export?mission_id=X` → returns JSON file download (all `ReplayFrame` records serialized)
  - In `services/sim-engine/sim/replay/export.py`: implement `MissionExporter`
    - `export_json(mission_id: str) -> str`: queries all DuckDB frames, serializes to JSON string
    - Returns as `application/json` attachment response

  **Must NOT do**:
  - No CSV export — JSON only
  - No server-side PDF/report generation
  - No D3 animations — static chart renders on data load only

  **Recommended Agent Profile**:
  - **Category**: `visual-engineering`
    - Reason: D3/Visx chart rendering + React panel + file download handling
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 8 (with T34–T37)
  - **Blocks**: None (final phase, terminal tasks)
  - **Blocked By**: T36 (metrics endpoint must exist)

  **References**:

  **Pattern References**:
  - `apps/web/src/components/ReplayPanel.tsx` (T37) — panel slot pattern + mission selector to reuse/extract
  - `services/sim-engine/sim/db/duckdb_writer.py` (T10) — DuckDB read pattern for exporter

  **External References**:
  - Visx docs: `https://airbnb.io/visx/docs/xychart` — XYChart / LineSeries API for timeseries charts

  **Acceptance Criteria**:
  - [ ] Metrics panel renders KPI cards and both charts in browser
  - [ ] `curl -X POST "http://localhost:8000/api/v1/replay/export?mission_id=seed-001"` → JSON file download

  **QA Scenarios**:
  ```
  Scenario: Metrics panel renders KPI cards and charts
    Tool: Playwright
    Preconditions: Full stack, ≥30 replay frames, metrics endpoint returning data
    Steps:
      1. Navigate to http://localhost:5173
      2. Wait for `[data-testid="metrics-panel"]` timeout 10s
      3. Assert: `[data-testid="kpi-card"]` count ≥ 4
      4. Assert: `[data-testid="comms-chart"]` SVG element exists
      5. Assert: `[data-testid="survival-chart"]` SVG element exists
      6. Screenshot full panel
    Expected Result: KPI cards + 2 charts rendered
    Failure Indicators: no KPI cards, charts missing SVG
    Evidence: .sisyphus/evidence/task-38-metrics-panel.png

  Scenario: Export returns downloadable JSON
    Tool: Bash (curl)
    Steps:
      1. curl -sf -X POST "http://localhost:8000/api/v1/replay/export?mission_id=seed-001" -o /tmp/export.json
      2. python3 -c "
  import json
  d = json.load(open('/tmp/export.json'))
  assert isinstance(d, list), 'Expected array of frames'
  assert len(d) >= 10, f'Expected >=10 frames, got {len(d)}'
  assert 'tick' in d[0] and 'asset_states_json' in d[0]
  print(f'Export OK: {len(d)} frames')"
    Expected Result: prints "Export OK: N frames"
    Evidence: .sisyphus/evidence/task-38-export.txt
  ```

  **Commit**: YES (group with Phase 8)

---

> 4 review agents run in PARALLEL. ALL must APPROVE. Present consolidated results to user and get explicit "okay" before completing. ALL must APPROVE. Present consolidated results to user and get explicit "okay" before completing.

- [ ] F1. **Plan Compliance Audit** — `oracle`
  Read the plan end-to-end. For each "Must Have": verify implementation exists. For each "Must NOT Have": search codebase for forbidden patterns. Check evidence files exist. Compare deliverables against plan.
  Output: `Must Have [N/N] | Must NOT Have [N/N] | Tasks [N/N] | VERDICT: APPROVE/REJECT`

- [ ] F2. **Code Quality Review** — `unspecified-high`
  Run `tsc --noEmit` + `ruff check services/` + `pytest services/ -x`. Review changed files for `as any`, `@ts-ignore`, empty catches, `print()` in prod, commented code, unused imports. AI slop check: excessive comments, over-abstraction, generic names.
  Output: `Build [PASS/FAIL] | Lint [PASS/FAIL] | Tests [N pass/N fail] | VERDICT`

- [ ] F3. **Real Integration QA** — `unspecified-high`
  Start from `docker compose up -d` clean state. Execute EVERY QA scenario from EVERY task. Test cross-service integration (sim → Redpanda → orchestrator → frontend). Test contested scenario: inject degradation zone, verify asset fallback, verify explanation panel updates. Save evidence to `.sisyphus/evidence/final-qa/`.
  Output: `Scenarios [N/N pass] | Integration [N/N] | Edge Cases [N tested] | VERDICT`

- [ ] F4. **Scope Fidelity Check** — `deep`
  For each task: read "What to do", read actual diff. Verify 1:1. Detect cross-task contamination. Flag unaccounted changes. Verify no forbidden patterns (3D, voice, real pathfinding, COMSEC, auth).
  Output: `Tasks [N/N compliant] | Contamination [CLEAN/N issues] | Unaccounted [N files] | VERDICT`

---

## Commit Strategy

Each phase = one merge-ready commit group. Commit per phase after verification passes.

- **Phase 1**: `feat(infra): monorepo scaffold, Redpanda, service stubs, shared types`
- **Phase 2**: `feat(data): domain model, SQLite migrations, DuckDB schema, seed data`
- **Phase 3**: `feat(sim): 2D world engine, asset state machines, sensor model, WebSocket bridge`
- **Phase 4**: `feat(teams): team leaders, greedy allocator, local replan, team UI panel`
- **Phase 5**: `feat(orchestrator): mission decomposition, fleet constraints, commander loop, planning UI`
- **Phase 6**: `feat(copilot): LLMProvider interface, Copilot SDK integration, intent parsing, explainability`
- **Phase 7**: `feat(contested): signal degradation zones, packet loss, GPS drift, autonomous fallback`
- **Phase 8**: `feat(replay): event log, replay engine, metrics dashboard, mission export`

---

## Success Criteria

### Verification Commands
```bash
# All services healthy
docker compose up -d && sleep 15 && \
  curl -sf http://localhost:8000/health && \
  curl -sf http://localhost:8001/health && \
  curl -sf http://localhost:8002/health && \
  echo "All services OK"

# Redpanda topics exist
docker compose exec redpanda-0 rpk topic list | grep -E "commands|events|telemetry|alerts|explanations"

# Mission from text (mock)
curl -sf -X POST http://localhost:8001/api/v1/intent/parse \
  -H "Content-Type: application/json" \
  -d '{"text":"Search sector B2-D4, maintain relay, keep 30% reserve"}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['objectives']"

# Sim running with assets
curl -sf http://localhost:8000/api/v1/sim/status \
  | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['tick']>0 and len(d['assets'])>0"

# Replay determinism
curl -sf -X POST http://localhost:8000/api/v1/replay/run \
  -H "Content-Type: application/json" \
  -d '{"mission_id":"seed-001","speed":10}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['deterministic']==True"
```

### Final Checklist
- [ ] All 8 phases verified with automated acceptance criteria
- [ ] All "Must Have" present and tested
- [ ] All "Must NOT Have" absent (checked by F4)
- [ ] `docker compose up` works on clean machine with no manual steps
- [ ] Operator can complete the core demo scenario end-to-end
- [ ] Replay produces identical outcome from same seed (F3 verified)
