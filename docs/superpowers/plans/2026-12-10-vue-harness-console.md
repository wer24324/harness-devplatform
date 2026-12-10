# Vue Harness Console Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a polished, responsive Vue console that simulates and explains the repository's Agent Harness execution lifecycle.

**Architecture:** A standalone Vite application lives in `frontend/` and leaves the Python package and root introduction page unchanged. Typed seed data and a single `useHarnessRuns()` composable own run state, simulation timers, selection, filtering, and derived metrics; focused Vue components render the global rail, run navigation, execution timeline, prompt composer, and inspector.

**Tech Stack:** Vue 3, TypeScript, Vite, Vitest, Vue Test Utils, jsdom, lucide-vue-next, plain CSS

**Spec:** `docs/superpowers/specs/2026-12-10-vue-harness-console-design.md`

## Global Constraints

- The implementation is frontend-only and must not add an HTTP or WebSocket backend.
- Never place an Aliyun API key or any other secret in frontend source.
- Preserve the existing root `index.html`, Python sources, `.idea/`, and generated `my-agent/`.
- Use Vue 3 with TypeScript and Vite under `frontend/`.
- Use `lucide-vue-next` for interface icons.
- Keep standard corner radii at or below 8px.
- The first screen must be the usable Harness console, not a landing page.
- Display the local simulator boundary explicitly.
- Support successful, running, idle, stopped, guardrail, timeout, and error states.
- Respect reduced motion and keep all actions keyboard accessible.

---

## File Structure

```text
frontend/
├── index.html                         # Vite HTML entry point
├── package.json                       # scripts and frontend dependencies
├── tsconfig.json                      # TypeScript project references
├── tsconfig.app.json                  # Vue application compiler settings
├── tsconfig.node.json                 # Vite configuration compiler settings
├── vite.config.ts                     # Vite and Vitest configuration
└── src/
    ├── App.vue                        # shell composition and overlay state
    ├── main.ts                        # Vue application bootstrap
    ├── env.d.ts                       # Vue SFC typings
    ├── components/
    │   ├── ExecutionTimeline.vue      # ordered lifecycle event list
    │   ├── GlobalRail.vue             # primary product destinations
    │   ├── PayloadViewer.vue          # expandable structured JSON
    │   ├── PromptComposer.vue         # prompt input and run controls
    │   ├── RunHeader.vue              # selected run identity and actions
    │   ├── RunInspector.vue           # overview/trace/metrics/chain tabs
    │   ├── RunSidebar.vue             # filters and selectable run history
    │   ├── StatusBadge.vue            # shared status presentation
    │   └── TimelineEvent.vue          # one event row and payload details
    ├── composables/
    │   └── useHarnessRuns.ts          # state, timers, filtering, simulation
    ├── data/
    │   └── seedRuns.ts                # completed and failure sample runs
    ├── styles/
    │   └── main.css                   # tokens, layout, components, responsive
    ├── tests/
    │   ├── App.spec.ts                # user-facing integration behavior
    │   ├── PromptComposer.spec.ts      # keyboard behavior
    │   ├── RunInspector.spec.ts        # tabs and clipboard behavior
    │   ├── setup.ts                    # test cleanup and browser mocks
    │   └── useHarnessRuns.spec.ts      # state machine and timer behavior
    └── types/
        └── harness.ts                  # shared run/event/metric contracts
```

## Interfaces

The following contracts are fixed across tasks:

```ts
export type RunStatus =
  | "idle"
  | "running"
  | "completed"
  | "guardrail_tripped"
  | "timeout"
  | "error"
  | "stopped";

export type EventKind =
  | "input"
  | "guardrail"
  | "agent"
  | "llm"
  | "tool_call"
  | "tool_result"
  | "output"
  | "error";

export interface HarnessEvent {
  id: string;
  kind: EventKind;
  title: string;
  summary: string;
  status: "pending" | "running" | "completed" | "error";
  timestamp: string;
  durationMs?: number;
  payload?: Record<string, unknown>;
}

export interface ToolMetric {
  toolName: string;
  calls: number;
  errors: number;
  totalDurationMs: number;
}

export interface RunMetrics {
  turns: number;
  inputTokens: number;
  outputTokens: number;
  totalTokens: number;
  totalDurationMs: number;
  handoffCount: number;
  toolMetrics: ToolMetric[];
}

export interface HarnessRun {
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
  errorMessage?: string;
}

export type RunFilter = "all" | "running" | "completed" | "failed";
export type InspectorTab = "overview" | "trace" | "metrics" | "chain";
```

---

### Task 1: Scaffold the Vue Application and Typed Seed Data

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.app.json`
- Create: `frontend/tsconfig.node.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/src/env.d.ts`
- Create: `frontend/src/main.ts`
- Create: `frontend/src/types/harness.ts`
- Create: `frontend/src/data/seedRuns.ts`
- Create: `frontend/src/tests/setup.ts`
- Create: `frontend/src/tests/useHarnessRuns.spec.ts`
- Modify: `.gitignore`

**Interfaces:**
- Produces: `HarnessRun`, `HarnessEvent`, `RunStatus`, `RunFilter`, `InspectorTab`, and `seedRuns: HarnessRun[]`.
- Consumes: no application interfaces.

- [ ] **Step 1: Add the frontend package and compiler configuration**

Use scripts that work from `frontend/`:

```json
{
  "name": "agent-harness-console",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc -b && vite build",
    "test": "vitest run",
    "test:watch": "vitest"
  }
}
```

Add runtime dependencies for `vue` and `lucide-vue-next`, and development
dependencies for Vite, TypeScript, `vue-tsc`, Vitest, jsdom,
`@vitejs/plugin-vue`, and `@vue/test-utils`. Configure Vitest with jsdom,
globals, `src/tests/setup.ts`, and CSS enabled.

- [ ] **Step 2: Define the shared Harness contracts**

Create `frontend/src/types/harness.ts` with the exact interfaces from the
plan's Interfaces section and these helpers:

```ts
export const failedStatuses: RunStatus[] = [
  "guardrail_tripped",
  "timeout",
  "error",
  "stopped",
];

export const statusLabels: Record<RunStatus, string> = {
  idle: "待运行",
  running: "运行中",
  completed: "已完成",
  guardrail_tripped: "护栏拦截",
  timeout: "已超时",
  error: "执行失败",
  stopped: "已停止",
};
```

- [ ] **Step 3: Write the failing seed-data assertions**

Add initial assertions to `frontend/src/tests/useHarnessRuns.spec.ts`:

```ts
import { describe, expect, it } from "vitest";
import { seedRuns } from "../data/seedRuns";

describe("seedRuns", () => {
  it("contains a complete order support execution", () => {
    const run = seedRuns.find((item) => item.id === "run_demo_order");
    expect(run?.status).toBe("completed");
    expect(run?.agent).toBe("OrderSupportAgent");
    expect(run?.model).toBe("qwen4-max");
    expect(run?.metrics.turns).toBe(2);
    expect(run?.metrics.toolMetrics[0]).toMatchObject({
      toolName: "query_order_tool",
      calls: 1,
      errors: 0,
    });
    expect(run?.events.map((event) => event.kind)).toEqual([
      "input",
      "guardrail",
      "agent",
      "llm",
      "tool_call",
      "tool_result",
      "llm",
      "output",
    ]);
  });

  it("contains guardrail and timeout examples", () => {
    expect(seedRuns.some((run) => run.status === "guardrail_tripped")).toBe(true);
    expect(seedRuns.some((run) => run.status === "timeout")).toBe(true);
  });
});
```

- [ ] **Step 4: Run the seed-data test and verify it fails**

Run:

```bash
cd frontend
npm install
npm test -- src/tests/useHarnessRuns.spec.ts
```

Expected: FAIL because `src/data/seedRuns.ts` does not exist.

- [ ] **Step 5: Implement the seed runs**

Create three fully populated runs:

```ts
export const seedRuns: HarnessRun[] = [
  completedOrderRun,
  guardrailRun,
  timeoutRun,
];
```

`completedOrderRun` uses:

```ts
{
  id: "run_demo_order",
  traceId: "trace_a6d924f18a7643d8bcf53ce356bff22e",
  title: "查询 ORD-10086 物流状态",
  userInput: "帮我查一下订单 ORD-10086 的当前状态",
  agent: "OrderSupportAgent",
  model: "qwen4-max",
  status: "completed",
  metrics: {
    turns: 2,
    inputTokens: 536,
    outputTokens: 268,
    totalTokens: 804,
    totalDurationMs: 5124,
    handoffCount: 0,
    toolMetrics: [{
      toolName: "query_order_tool",
      calls: 1,
      errors: 0,
      totalDurationMs: 84,
    }],
  },
}
```

Its payloads show `order_id: "ORD-10086"` and a result with
`status: "SHIPPED"`, `carrier: "SF-Express"`, and a Chinese final response.
The guardrail sample blocks an attempt to reveal an API key. The timeout sample
ends after an LLM event and includes `Agent 执行超时 (30s)`.

- [ ] **Step 6: Ignore frontend build products and rerun tests**

Append:

```gitignore
frontend/node_modules/
frontend/dist/
frontend/coverage/
```

Run:

```bash
cd frontend
npm test -- src/tests/useHarnessRuns.spec.ts
npm run build
```

Expected: seed tests PASS. The build may fail only because `App.vue` is not
created until Task 3; record that expected intermediate failure and continue.

- [ ] **Step 7: Commit the scaffold**

```bash
git add .gitignore frontend/package.json frontend/package-lock.json frontend/index.html frontend/tsconfig*.json frontend/vite.config.ts frontend/src
git commit -m "chore: scaffold Vue harness console"
```

---

### Task 2: Implement the Harness Run State Machine

**Files:**
- Create: `frontend/src/composables/useHarnessRuns.ts`
- Modify: `frontend/src/tests/useHarnessRuns.spec.ts`

**Interfaces:**
- Consumes: `HarnessRun`, `HarnessEvent`, `RunFilter`, `failedStatuses`, and `seedRuns`.
- Produces:

```ts
export function useHarnessRuns(): {
  runs: Ref<HarnessRun[]>;
  selectedRunId: Ref<string>;
  selectedRun: ComputedRef<HarnessRun>;
  filter: Ref<RunFilter>;
  filteredRuns: ComputedRef<HarnessRun[]>;
  isRunning: ComputedRef<boolean>;
  selectRun: (id: string) => void;
  createRun: (prompt: string) => string;
  stopRun: () => void;
  clearRun: () => void;
  rerun: () => string | undefined;
  dispose: () => void;
};
```

- [ ] **Step 1: Add failing selection and filtering tests**

```ts
import { useHarnessRuns } from "../composables/useHarnessRuns";

it("selects runs and filters failed statuses", () => {
  const harness = useHarnessRuns();
  harness.selectRun("run_demo_guardrail");
  expect(harness.selectedRun.value.status).toBe("guardrail_tripped");

  harness.filter.value = "failed";
  expect(harness.filteredRuns.value.map((run) => run.status)).toEqual([
    "guardrail_tripped",
    "timeout",
  ]);
  harness.dispose();
});
```

- [ ] **Step 2: Run the test and verify it fails**

Run:

```bash
cd frontend
npm test -- src/tests/useHarnessRuns.spec.ts
```

Expected: FAIL because `useHarnessRuns.ts` does not exist.

- [ ] **Step 3: Implement immutable seed cloning, selection, and filters**

Use `structuredClone(seedRuns)` so tests and application instances do not share
mutable state. The computed filter rules are:

```ts
const filteredRuns = computed(() => {
  if (filter.value === "all") return runs.value;
  if (filter.value === "failed") {
    return runs.value.filter((run) => failedStatuses.includes(run.status));
  }
  return runs.value.filter((run) => run.status === filter.value);
});
```

`selectRun()` must ignore unknown IDs rather than making selection invalid.

- [ ] **Step 4: Add failing simulation tests with fake timers**

```ts
it("advances a new run through the complete lifecycle", async () => {
  vi.useFakeTimers();
  const harness = useHarnessRuns();
  const id = harness.createRun("查询订单 ORD-10086");

  expect(harness.selectedRunId.value).toBe(id);
  expect(harness.selectedRun.value.status).toBe("running");
  expect(harness.selectedRun.value.events[0].kind).toBe("input");

  await vi.runAllTimersAsync();

  expect(harness.selectedRun.value.status).toBe("completed");
  expect(harness.selectedRun.value.events.at(-1)?.kind).toBe("output");
  expect(harness.selectedRun.value.metrics).toMatchObject({
    turns: 2,
    totalTokens: 804,
  });
  harness.dispose();
  vi.useRealTimers();
});

it("stops an active run and cancels pending events", async () => {
  vi.useFakeTimers();
  const harness = useHarnessRuns();
  harness.createRun("查询订单 ORD-10086");
  await vi.advanceTimersByTimeAsync(900);
  harness.stopRun();
  const count = harness.selectedRun.value.events.length;
  await vi.runAllTimersAsync();

  expect(harness.selectedRun.value.status).toBe("stopped");
  expect(harness.selectedRun.value.events).toHaveLength(count);
  harness.dispose();
  vi.useRealTimers();
});
```

- [ ] **Step 5: Implement cancellable simulation timers**

Use a module-local sequence generator and an instance-local timer set:

```ts
const timers = new Set<ReturnType<typeof setTimeout>>();

function schedule(delay: number, action: () => void) {
  const timer = setTimeout(() => {
    timers.delete(timer);
    action();
  }, delay);
  timers.add(timer);
}

function cancelTimers() {
  timers.forEach(clearTimeout);
  timers.clear();
}
```

`createRun()` trims the prompt, throws `Error("Prompt is required")` for an
empty value, creates `run_<timestamp>_<sequence>` and
`trace_<32 hexadecimal characters>`, unshifts the run, selects it, and schedules
events at 350, 800, 1250, 1850, 2450, 3150, and 3900 milliseconds. Every
mutation replaces the target run object so Vue computed values update
predictably.

- [ ] **Step 6: Add and implement clear and rerun behavior**

Test:

```ts
it("clears and reruns the selected prompt with fresh identifiers", () => {
  const harness = useHarnessRuns();
  harness.selectRun("run_demo_order");
  harness.clearRun();
  expect(harness.selectedRun.value.status).toBe("idle");
  expect(harness.selectedRun.value.events).toEqual([]);

  const rerunId = harness.rerun();
  expect(rerunId).not.toBe("run_demo_order");
  expect(harness.selectedRun.value.traceId).toMatch(/^trace_[a-f0-9]{32}$/);
  harness.dispose();
});
```

`clearRun()` keeps run identity and prompt but resets metrics, errors, events,
and status. `rerun()` captures the prompt before calling `createRun()`.

- [ ] **Step 7: Run the complete composable test file**

Run:

```bash
cd frontend
npm test -- src/tests/useHarnessRuns.spec.ts
```

Expected: all state-machine tests PASS.

- [ ] **Step 8: Commit the state machine**

```bash
git add frontend/src/composables/useHarnessRuns.ts frontend/src/tests/useHarnessRuns.spec.ts
git commit -m "feat: simulate harness run lifecycle"
```

---

### Task 3: Build the Operational Shell and Execution Timeline

**Files:**
- Create: `frontend/src/App.vue`
- Create: `frontend/src/components/GlobalRail.vue`
- Create: `frontend/src/components/RunSidebar.vue`
- Create: `frontend/src/components/RunHeader.vue`
- Create: `frontend/src/components/StatusBadge.vue`
- Create: `frontend/src/components/ExecutionTimeline.vue`
- Create: `frontend/src/components/TimelineEvent.vue`
- Create: `frontend/src/components/PayloadViewer.vue`
- Create: `frontend/src/tests/App.spec.ts`

**Interfaces:**
- Consumes: all values returned by `useHarnessRuns()`.
- Produces:
  - `RunSidebar` emits `select`, `create`, and `update:filter`.
  - `RunHeader` emits `toggle-sidebar`, `toggle-inspector`, `rerun`, `stop`, and
    `clear`.
  - `ExecutionTimeline` accepts `events`, `runStatus`, and `errorMessage`.

- [ ] **Step 1: Write the failing shell integration test**

```ts
import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import App from "../App.vue";

describe("App", () => {
  it("renders the default run and switches history", async () => {
    const wrapper = mount(App);
    expect(wrapper.text()).toContain("查询 ORD-10086 物流状态");
    expect(wrapper.text()).toContain("query_order_tool");
    expect(wrapper.text()).toContain("SF-Express");

    await wrapper.get('[data-run-id="run_demo_guardrail"]').trigger("click");
    expect(wrapper.text()).toContain("护栏拦截");
    expect(wrapper.text()).toContain("敏感凭据");
  });
});
```

- [ ] **Step 2: Run the shell test and verify it fails**

Run:

```bash
cd frontend
npm test -- src/tests/App.spec.ts
```

Expected: FAIL because `App.vue` does not exist.

- [ ] **Step 3: Implement the shell composition**

`App.vue` owns only panel visibility and wires the composable:

```vue
<script setup lang="ts">
import { onBeforeUnmount, ref } from "vue";
import { useHarnessRuns } from "./composables/useHarnessRuns";

const sidebarOpen = ref(false);
const inspectorOpen = ref(false);
const harness = useHarnessRuns();
onBeforeUnmount(harness.dispose);
</script>

<template>
  <div class="app-shell">
    <GlobalRail />
    <RunSidebar
      :class="{ 'is-open': sidebarOpen }"
      :runs="harness.filteredRuns.value"
      :selected-run-id="harness.selectedRunId.value"
      :filter="harness.filter.value"
      @select="harness.selectRun"
      @update:filter="harness.filter.value = $event"
    />
    <main class="workspace">
      <RunHeader :run="harness.selectedRun.value" />
      <ExecutionTimeline
        :events="harness.selectedRun.value.events"
        :run-status="harness.selectedRun.value.status"
        :error-message="harness.selectedRun.value.errorMessage"
      />
    </main>
  </div>
</template>
```

Adapt ref unwrapping to Vue template semantics during implementation; do not
introduce a second state store.

- [ ] **Step 4: Implement global rail, run sidebar, header, and status badge**

Required visible content:

```text
Agent Harness
工作台
Harness
Trace
设置
新建运行
全部
运行中
已完成
异常
```

`RunSidebar` uses a real button for each run with `data-run-id`, title, agent,
relative time, and `StatusBadge`. `RunHeader` shows selected agent, model,
simulator label, run status, and compact icon actions with `aria-label`.

- [ ] **Step 5: Implement timeline events and structured payloads**

Map event kinds to lucide icons and labels. `PayloadViewer` uses a native
button and an expanded `<pre>`:

```vue
<button
  class="payload-toggle"
  type="button"
  :aria-expanded="expanded"
  @click="expanded = !expanded"
>
  <ChevronRight :class="{ rotated: expanded }" :size="14" />
  {{ label }}
</button>
<pre v-if="expanded">{{ JSON.stringify(payload, null, 2) }}</pre>
```

The timeline includes a vertical guide, semantic event status, timestamp,
duration, summary, and payload. Empty runs show an unframed empty state with a
short instruction to enter a task below. Error runs show their error message
after the final event.

- [ ] **Step 6: Add the payload expansion assertion**

```ts
it("expands structured tool payloads", async () => {
  const wrapper = mount(App);
  const toggle = wrapper.findAll("button").find((button) =>
    button.text().includes("查看参数"),
  );
  expect(toggle).toBeDefined();
  await toggle!.trigger("click");
  expect(wrapper.text()).toContain('"order_id": "ORD-10086"');
});
```

- [ ] **Step 7: Run shell tests**

Run:

```bash
cd frontend
npm test -- src/tests/App.spec.ts
```

Expected: all shell and timeline tests PASS.

- [ ] **Step 8: Commit the shell**

```bash
git add frontend/src/App.vue frontend/src/components frontend/src/tests/App.spec.ts
git commit -m "feat: add harness execution workspace"
```

---

### Task 4: Add the Prompt Composer and Run Inspector

**Files:**
- Create: `frontend/src/components/PromptComposer.vue`
- Create: `frontend/src/components/RunInspector.vue`
- Create: `frontend/src/tests/PromptComposer.spec.ts`
- Create: `frontend/src/tests/RunInspector.spec.ts`
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/tests/App.spec.ts`

**Interfaces:**
- Consumes: selected `HarnessRun`, `isRunning`, and the composable run actions.
- Produces:
  - `PromptComposer` emits `submit(prompt: string)` and `stop`.
  - `RunInspector` emits `close` on narrow-screen dismissal.

- [ ] **Step 1: Write failing composer keyboard tests**

```ts
import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import PromptComposer from "../components/PromptComposer.vue";

describe("PromptComposer", () => {
  it("submits with Enter and keeps Shift+Enter for a new line", async () => {
    const wrapper = mount(PromptComposer, {
      props: { running: false },
    });
    const textarea = wrapper.get("textarea");
    await textarea.setValue("查询订单 ORD-10086");
    await textarea.trigger("keydown", { key: "Enter", shiftKey: true });
    expect(wrapper.emitted("submit")).toBeUndefined();

    await textarea.trigger("keydown", { key: "Enter", shiftKey: false });
    expect(wrapper.emitted("submit")?.[0]).toEqual(["查询订单 ORD-10086"]);
    expect((textarea.element as HTMLTextAreaElement).value).toBe("");
  });

  it("rejects whitespace-only prompts", async () => {
    const wrapper = mount(PromptComposer, {
      props: { running: false },
    });
    await wrapper.get("textarea").setValue("   ");
    await wrapper.get("form").trigger("submit");
    expect(wrapper.emitted("submit")).toBeUndefined();
  });
});
```

- [ ] **Step 2: Implement the prompt composer**

The composer contains:

- a four-line maximum auto-growing textarea;
- attachment, agent, permission, and model controls as nonfunctional visual
  context;
- an active `qwen4-max` model label;
- a send icon while idle and a stop icon while running;
- visible `Enter 发送，Shift+Enter 换行` text;
- a `前端模拟` status label.

Use a `<form>` so keyboard and button submission share one path. Keep the send
button disabled when trimmed input is empty.

- [ ] **Step 3: Write failing inspector tests**

```ts
import { mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";
import RunInspector from "../components/RunInspector.vue";
import { seedRuns } from "../data/seedRuns";

describe("RunInspector", () => {
  it("switches tabs and copies the invocation chain", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText } });
    const wrapper = mount(RunInspector, {
      props: { run: seedRuns[0], open: true },
    });

    await wrapper.get('[data-tab="metrics"]').trigger("click");
    expect(wrapper.text()).toContain("804");
    expect(wrapper.text()).toContain("query_order_tool");

    await wrapper.get('[data-tab="chain"]').trigger("click");
    expect(wrapper.text()).toContain("HarnessRunner.execute");
    await wrapper.get('[aria-label="复制完整调用链路"]').trigger("click");
    expect(writeText).toHaveBeenCalledWith(
      expect.stringContaining("legacy_query_order_status"),
    );
  });
});
```

- [ ] **Step 4: Implement inspector tabs and copy actions**

The four tabs show:

```text
Overview: status, agent, model, duration, turns, tokens, tool health
Trace: run ID, trace ID, timestamps, and event span list
Metrics: token split, duration, handoffs, tool calls/errors/duration
Chain: ordered invocation nodes and a "前端模拟边界" notice
```

Use this exported constant so tests and UI share exact chain text:

```ts
export const invocationChain = [
  "Vue Prompt Composer",
  "Local Run Simulator",
  "Input Guardrail",
  "HarnessRunner.execute",
  "AgentRegistry / OrderSupportAgent",
  "Qwen qwen4-max / Turn 1",
  "query_order_tool",
  "safe_tool",
  "asyncio.to_thread",
  "legacy_query_order_status",
  "Qwen qwen4-max / Turn 2",
  "Final Output",
  "RunMetrics",
  "Trace JSONL",
] as const;
```

Copy buttons expose a transient `已复制` confirmation and handle rejected
clipboard promises by selecting no alternate browser API.

- [ ] **Step 5: Wire composer and inspector into App**

`App.vue` calls:

```ts
function submitPrompt(prompt: string) {
  harness.createRun(prompt);
  sidebarOpen.value = false;
}
```

It passes `rerun`, `stopRun`, and `clearRun` to `RunHeader`, and places
`PromptComposer` after the scrollable timeline. Overlay backdrops close the run
sidebar and inspector on narrow screens without changing selection.

- [ ] **Step 6: Add a full create-run integration assertion**

```ts
it("creates a simulated run from the composer", async () => {
  vi.useFakeTimers();
  const wrapper = mount(App);
  await wrapper.get("textarea").setValue("帮我查一下订单 ORD-10086");
  await wrapper.get("form").trigger("submit");
  expect(wrapper.text()).toContain("运行中");

  await vi.runAllTimersAsync();
  expect(wrapper.text()).toContain("订单 ORD-10086 已发货");
  vi.useRealTimers();
});
```

- [ ] **Step 7: Run interaction tests**

Run:

```bash
cd frontend
npm test -- src/tests/PromptComposer.spec.ts src/tests/RunInspector.spec.ts src/tests/App.spec.ts
```

Expected: all composer, inspector, and integration tests PASS.

- [ ] **Step 8: Commit interactions**

```bash
git add frontend/src/App.vue frontend/src/components/PromptComposer.vue frontend/src/components/RunInspector.vue frontend/src/tests
git commit -m "feat: add run composer and inspector"
```

---

### Task 5: Finish the Visual System and Responsive Behavior

**Files:**
- Create: `frontend/src/styles/main.css`
- Modify: `frontend/src/main.ts`
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/components/*.vue`
- Modify: `frontend/src/tests/App.spec.ts`

**Interfaces:**
- Consumes: stable class names from Tasks 3 and 4.
- Produces: desktop four-region layout, tablet slide-over panels, and mobile
  layout without overlap.

- [ ] **Step 1: Add a structural accessibility test**

```ts
it("exposes operational regions and accessible icon actions", () => {
  const wrapper = mount(App);
  expect(wrapper.find("nav[aria-label='主导航']").exists()).toBe(true);
  expect(wrapper.find("aside[aria-label='运行记录']").exists()).toBe(true);
  expect(wrapper.find("main").exists()).toBe(true);
  expect(wrapper.find("aside[aria-label='运行检查器']").exists()).toBe(true);
  expect(wrapper.findAll("button[aria-label]").length).toBeGreaterThan(5);
});
```

- [ ] **Step 2: Define global tokens and fixed application geometry**

Create tokens for neutral canvas, blue primary, green success, amber warning,
red error, indigo agent context, border, text, muted text, and shadows.
Desktop geometry:

```css
.app-shell {
  display: grid;
  grid-template-columns: 64px 260px minmax(520px, 1fr) 340px;
  height: 100dvh;
  min-width: 0;
  overflow: hidden;
}
```

Use `minmax(0, 1fr)`, stable 32/36/40px control sizes, and `overflow-wrap:
anywhere` for identifiers. Do not use decorative gradients or background
orbs.

- [ ] **Step 3: Style the operational surfaces**

Required details:

- 64px white icon rail with a blue cube-like Harness mark;
- 260px cool-gray run sidebar;
- white central workspace with a 56px header;
- timeline width capped near 820px while preserving full mobile width;
- 340px inspector separated by a border;
- sticky bottom composer with a subtle focus shadow;
- status chips with icon plus text;
- tool calls rendered as compact bordered rows rather than nested cards;
- JSON shown in a cool neutral monospace block;
- 150ms transitions only for hover, panel, expansion, and status progress.

- [ ] **Step 4: Implement tablet and mobile breakpoints**

At `max-width: 1180px`, make the inspector fixed and slide from the right. At
`max-width: 820px`, make the run sidebar fixed and slide from the left. At
`max-width: 560px`, reduce the rail to 52px, workspace header density, composer
padding, and event metadata columns. Ensure the next timeline item remains
visible and the composer never covers the final event.

Add:

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
  }
}
```

- [ ] **Step 5: Run tests and production build**

Run:

```bash
cd frontend
npm test
npm run build
```

Expected: all tests PASS and Vite creates `frontend/dist/` without TypeScript
errors.

- [ ] **Step 6: Commit the visual system**

```bash
git add frontend/src/styles frontend/src/main.ts frontend/src/App.vue frontend/src/components frontend/src/tests/App.spec.ts
git commit -m "style: finish responsive harness console"
```

---

### Task 6: Browser Verification and Final Documentation

**Files:**
- Create: `frontend/README.md`
- Modify: `docs/superpowers/specs/2026-12-10-vue-harness-console-design.md`

**Interfaces:**
- Consumes: production-ready frontend from Tasks 1-5.
- Produces: verified local URL and concise operating documentation.

- [ ] **Step 1: Document local operation and the simulation boundary**

`frontend/README.md` must contain:

```text
npm install
npm run dev
npm test
npm run build
```

Explain that the page is frontend-only, all runs are local simulations, no API
key is required, and a future live adapter should replace the composable's
simulation boundary rather than placing secrets in Vue.

- [ ] **Step 2: Mark the design specification implemented**

Change:

```text
Status: Proposed
```

to:

```text
Status: Implemented
```

Do this only after tests and build pass.

- [ ] **Step 3: Start the Vite server**

Run:

```bash
cd frontend
npm run dev -- --host 127.0.0.1
```

Keep the process active and record the actual port Vite selects.

- [ ] **Step 4: Verify the desktop console in a browser**

At 1440x900:

- confirm all four regions are visible;
- select completed, guardrail, and timeout runs;
- expand tool arguments and results;
- switch all inspector tabs;
- submit a prompt and observe running then completed state;
- verify copy confirmation;
- inspect browser console for errors;
- capture a screenshot for visual inspection.

- [ ] **Step 5: Verify tablet and mobile layouts**

At 900x900 and 390x844:

- open and close the run sidebar;
- open and close the inspector;
- submit a prompt;
- confirm no horizontal document scroll;
- confirm controls and text do not overlap;
- confirm timeline content is not hidden beneath the composer;
- capture screenshots for visual inspection.

- [ ] **Step 6: Run final verification**

Run:

```bash
cd frontend
npm test
npm run build
git diff --check
git status --short
```

Expected: tests PASS, build PASS, no whitespace errors, and only intended
frontend, documentation, and `.gitignore` changes are listed.

- [ ] **Step 7: Commit documentation**

```bash
git add frontend/README.md docs/superpowers/specs/2026-12-10-vue-harness-console-design.md
git commit -m "docs: explain Vue harness console"
```
