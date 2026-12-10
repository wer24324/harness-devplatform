import { describe, expect, it, vi } from "vitest";
import { useHarnessRuns } from "../composables/useHarnessRuns";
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

  it("contains guardrail, timeout, and generic error examples", () => {
    expect(seedRuns.some((run) => run.status === "guardrail_tripped")).toBe(
      true,
    );
    expect(seedRuns.some((run) => run.status === "timeout")).toBe(true);
    expect(seedRuns.some((run) => run.status === "error")).toBe(true);
  });
});

describe("useHarnessRuns", () => {
  it("selects a known run and filters all failed outcomes", () => {
    const harness = useHarnessRuns();

    harness.selectRun("run_demo_guardrail");
    expect(harness.selectedRun.value.status).toBe("guardrail_tripped");

    harness.filter.value = "failed";
    expect(harness.filteredRuns.value.map((run) => run.status)).toEqual([
      "guardrail_tripped",
      "timeout",
      "error",
    ]);

    harness.dispose();
  });

  it("ignores an unknown run identifier", () => {
    const harness = useHarnessRuns();
    const selectedBefore = harness.selectedRunId.value;

    harness.selectRun("missing-run");

    expect(harness.selectedRunId.value).toBe(selectedBefore);
    harness.dispose();
  });

  it("advances a new run through the complete lifecycle", async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-12-10T10:00:00.000Z"));
    const harness = useHarnessRuns();

    const id = harness.createRun("查询订单 ORD-10086");

    expect(harness.selectedRunId.value).toBe(id);
    expect(harness.selectedRun.value.status).toBe("running");
    expect(harness.selectedRun.value.events[0]?.kind).toBe("input");

    await vi.runAllTimersAsync();

    expect(harness.selectedRun.value.status).toBe("completed");
    expect(harness.selectedRun.value.events.at(-1)?.kind).toBe("output");
    expect(harness.selectedRun.value.metrics).toMatchObject({
      turns: 2,
      totalTokens: 804,
    });
    expect(harness.selectedRun.value.traceId).toMatch(/^trace_[a-f0-9]{32}$/);

    harness.dispose();
  });

  it("stops an active run and cancels all pending events", async () => {
    vi.useFakeTimers();
    const harness = useHarnessRuns();
    harness.createRun("查询订单 ORD-10086");
    await vi.advanceTimersByTimeAsync(900);

    harness.stopRun();
    const eventCountAtStop = harness.selectedRun.value.events.length;
    await vi.runAllTimersAsync();

    expect(harness.selectedRun.value.status).toBe("stopped");
    expect(harness.selectedRun.value.events).toHaveLength(eventCountAtStop);
    expect(harness.selectedRun.value.errorMessage).toBe("运行已由用户停止");

    harness.dispose();
  });

  it("clears and reruns the selected prompt with fresh identifiers", () => {
    const harness = useHarnessRuns();
    harness.selectRun("run_demo_order");

    harness.clearRun();
    expect(harness.selectedRun.value.status).toBe("idle");
    expect(harness.selectedRun.value.events).toEqual([]);

    const rerunId = harness.rerun();
    expect(rerunId).toBeDefined();
    expect(rerunId).not.toBe("run_demo_order");
    expect(harness.selectedRun.value.userInput).toBe(
      "帮我查一下订单 ORD-10086 的当前状态",
    );
    expect(harness.selectedRun.value.traceId).toMatch(/^trace_[a-f0-9]{32}$/);

    harness.dispose();
  });

  it("rejects an empty prompt without creating a run", () => {
    const harness = useHarnessRuns();
    const countBefore = harness.runs.value.length;

    expect(() => harness.createRun("   ")).toThrowError("Prompt is required");
    expect(harness.runs.value).toHaveLength(countBefore);

    harness.dispose();
  });

  it("stops a background active run before creating another run", () => {
    vi.useFakeTimers();
    const harness = useHarnessRuns();
    const firstRunId = harness.createRun("查询订单 ORD-10086");
    harness.selectRun("run_demo_order");

    harness.createRun("查询订单 ORD-20001");

    expect(
      harness.runs.value.find((run) => run.id === firstRunId)?.status,
    ).toBe("stopped");
    expect(harness.selectedRun.value.status).toBe("running");
    harness.dispose();
  });

  it("creates a fresh idle draft without mutating history", () => {
    const harness = useHarnessRuns();
    const historyCount = harness.runs.value.length;

    const draftId = harness.newRun();

    expect(harness.runs.value).toHaveLength(historyCount + 1);
    expect(harness.selectedRunId.value).toBe(draftId);
    expect(harness.selectedRun.value).toMatchObject({
      title: "未命名运行",
      userInput: "",
      status: "idle",
      events: [],
    });
    expect(
      harness.runs.value.find((run) => run.id === "run_demo_order")?.status,
    ).toBe("completed");
    harness.dispose();
  });
});
