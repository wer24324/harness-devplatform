# Vue Harness Console Design

Date: 2026-12-10
Status: Implemented

## 1. Goal

Add a standalone Vue frontend that makes the existing Agent Harness execution
model visible and explorable. The interface should borrow the quiet, dense,
work-focused interaction language of the local jiuwenswarm project while using
the terminology and data contracts of this repository.

This phase is frontend-only. It does not add an HTTP or WebSocket API and does
not call Aliyun from the browser. Runs are simulated locally with data shaped
like the verified Python Harness execution.

## 2. Scope

### In scope

- A Vue 3, TypeScript, and Vite application under `frontend/`.
- A responsive Harness console with:
  - global navigation;
  - run/session navigation;
  - an execution timeline;
  - a prompt composer;
  - run controls;
  - an inspector with overview, trace, and metrics views.
- Local simulation of successful, running, failed, and empty states.
- Expandable tool arguments and tool results.
- A visible, copyable end-to-end invocation chain.
- Focused component and interaction tests.
- Production build and desktop/mobile browser verification.

### Out of scope

- Changes to the Python Agent Harness runtime.
- A FastAPI, Flask, or WebSocket transport.
- Direct browser access to an Aliyun API key.
- Authentication, persistence, multi-user synchronization, or server storage.
- Reimplementation of jiuwenswarm business logic or React components.

## 3. Reference Direction

The design references these jiuwenswarm qualities:

- a narrow icon rail plus a task/session sidebar;
- a light neutral shell with thin separators;
- compact operational controls;
- a large central work surface;
- low-radius panels and restrained shadows;
- visible Agent, model, permission, tool, and execution context.

The page will not copy jiuwenswarm branding or decorative artwork. It will use
the identity `Agent Harness` and focus immediately on the usable console.

## 4. Information Architecture

The desktop layout has four regions:

1. **Global rail**: product identity and destinations for Workbench, Harness,
   Traces, and Settings. Harness is active.
2. **Run sidebar**: create-run action, status filters, and recent run records.
3. **Execution workspace**: run header, execution timeline, and prompt
   composer.
4. **Inspector**: Overview, Trace, and Metrics tabs, plus a copyable invocation
   chain.

The two navigation regions are persistent on wide screens. At narrower widths:

- the inspector becomes a slide-over panel;
- the run sidebar can be toggled from the workspace header;
- the global rail remains available;
- the timeline and composer keep the main content width.

## 5. Primary User Flow

1. The application opens with a completed order-support run selected.
2. The user can inspect the prior input, guardrail result, LLM turns, tool call,
   tool result, final output, trace identifiers, and metrics.
3. The user can select another sample run to inspect loading and error states.
4. The user enters a prompt and submits it.
5. A local run is created and timeline events appear in sequence.
6. The run header and inspector metrics update while the simulation progresses.
7. The simulation ends in a completed state with a final answer.
8. The user can rerun, stop an active simulation, clear the current timeline,
   expand event payloads, switch inspector tabs, and copy identifiers or the
   full invocation chain.

## 6. Visual System

### Color

- Canvas: white and cool neutral gray.
- Primary accent: operational blue.
- Success: green.
- Warning: amber.
- Error: red.
- Agent/LLM context: a restrained indigo used only as a secondary semantic
  color, not as the dominant palette.

### Shape and depth

- Maximum standard radius: 8px.
- Hairline borders define regions.
- Shadows are limited to overlays, composer focus, and transient menus.
- Page sections remain unframed; cards are used only for repeated run records,
  event payloads, and bounded inspector content.

### Type and density

- System UI font stack for Chinese and Latin text.
- Monospace only for IDs, payloads, timing, and code-like values.
- Compact labels and controls, with a readable conversation column.
- No viewport-scaled font sizes and no decorative negative letter spacing.

### Icons and controls

- `lucide-vue-next` supplies interface icons.
- Icon-only actions include accessible labels and native tooltips.
- Tabs represent inspector views.
- Segmented controls represent run filters.
- Buttons are reserved for explicit commands.

## 7. Component Model

```text
App
├── GlobalRail
├── RunSidebar
│   ├── RunFilter
│   └── RunListItem
├── Workspace
│   ├── RunHeader
│   ├── ExecutionTimeline
│   │   └── TimelineEvent
│   │       └── PayloadViewer
│   └── PromptComposer
└── RunInspector
    ├── InspectorTabs
    ├── OverviewPanel
    ├── TracePanel
    ├── MetricsPanel
    └── InvocationChain
```

Components remain presentational where practical. Run selection, simulation,
and derived metrics live in a single composable so behavior is not distributed
across unrelated visual components.

## 8. Frontend Data Model

The frontend uses a typed model aligned with the Python runtime:

```ts
type RunStatus =
  | "idle"
  | "running"
  | "completed"
  | "guardrail_tripped"
  | "timeout"
  | "error"
  | "stopped";

interface HarnessRun {
  id: string;
  traceId: string;
  title: string;
  userInput: string;
  agent: string;
  model: string;
  status: RunStatus;
  createdAt: string;
  events: HarnessEvent[];
  metrics: RunMetrics;
}
```

Timeline events use a discriminated union:

```ts
type HarnessEvent =
  | InputEvent
  | GuardrailEvent
  | AgentEvent
  | LlmEvent
  | ToolCallEvent
  | ToolResultEvent
  | OutputEvent
  | ErrorEvent;
```

Each event contains a stable `id`, a semantic `kind`, display status, timestamp,
duration when applicable, summary text, and optional structured payload.

## 9. Seed Run

The default sample reflects the verified local execution:

- Agent: `OrderSupportAgent`
- Model: `qwen4-max`
- Input: `帮我查一下订单 ORD-10086 的当前状态`
- Status: `completed`
- LLM turns: `2`
- Tool: `query_order_tool`
- Tool calls: `1`
- Tool errors: `0`
- Result: order shipped through SF Express
- Duration: approximately five seconds
- Tokens: approximately 800

Additional sample runs cover a guardrail block and a timeout so the page has
meaningful status and error states without a backend.

## 10. Simulation State Machine

The local simulator has the following transitions:

```text
idle
  -> running.input
  -> running.guardrail
  -> running.llm_turn_1
  -> running.tool_call
  -> running.tool_result
  -> running.llm_turn_2
  -> completed
```

Submitting a prompt:

- creates unique local run and trace IDs;
- selects the new run;
- appends timed events using cancellable timers;
- updates turns, tool metrics, token estimates, and duration;
- disables duplicate submission while active.

Stopping a run clears pending timers and moves the run to `stopped`. Clearing a
run removes its events and returns it to `idle`. Rerunning uses the same prompt
but creates new IDs.

## 11. Displayed Invocation Chain

The inspector will expose the following chain as a visual ordered sequence:

```text
Vue Prompt Composer
-> Local Run Simulator
-> Input Guardrail
-> HarnessRunner.execute
-> AgentRegistry / OrderSupportAgent
-> Qwen qwen4-max / Turn 1
-> query_order_tool
-> safe_tool
-> asyncio.to_thread
-> legacy_query_order_status
-> Qwen qwen4-max / Turn 2
-> Final Output
-> RunMetrics
-> Trace JSONL
```

The UI labels the simulator boundary explicitly so users do not mistake the
prototype for a live Python connection.

## 12. Accessibility

- All actions are reachable by keyboard.
- The composer supports Enter to submit and Shift+Enter for a new line.
- Icon-only buttons have `aria-label` and title text.
- Active tabs and filters expose selection state.
- Status does not rely on color alone.
- Motion respects `prefers-reduced-motion`.
- Timeline status changes use a polite live region.

## 13. Testing

Focused tests will verify:

- seed runs render and can be selected;
- inspector tabs switch content;
- structured payloads expand and collapse;
- submitting a prompt creates and advances a run;
- stop and rerun behavior clears active timers;
- Enter and Shift+Enter composer behavior;
- status filtering;
- invocation-chain copy behavior through a mocked clipboard.

The final verification set is:

```text
npm test
npm run build
```

The built application will also be inspected in a real browser at desktop and
mobile dimensions. Console errors, overflow, clipping, and overlapping controls
are release blockers.

## 14. Project Placement

```text
frontend/
├── index.html
├── package.json
├── tsconfig*.json
├── vite.config.ts
└── src/
    ├── App.vue
    ├── main.ts
    ├── components/
    ├── composables/
    ├── data/
    ├── types/
    ├── styles/
    └── tests/
```

The existing root `index.html` remains unchanged as the project introduction
page. The Python package, generated `my-agent/`, and local `.idea/` directory
remain outside the frontend change.

## 15. Acceptance Criteria

- `frontend/` installs, tests, and builds independently.
- The first screen is the usable Harness console rather than a landing page.
- The layout is visually recognizable as inspired by jiuwenswarm without
  copying its brand assets.
- A user can create, inspect, stop, rerun, and clear a simulated run.
- Tool arguments and results are inspectable.
- Overview, trace, metrics, and invocation chain are available.
- Successful, running, empty, guardrail, timeout, and generic error states are
  represented.
- No secret or API key is present in frontend source or browser requests.
- Desktop and mobile layouts have no incoherent overlap or text clipping.
