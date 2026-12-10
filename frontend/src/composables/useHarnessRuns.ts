import { computed, ref } from "vue";
import { seedRuns } from "../data/seedRuns";
import {
  failedStatuses,
  type HarnessEvent,
  type HarnessRun,
  type RunFilter,
  type RunMetrics,
} from "../types/harness";

const emptyMetrics = (): RunMetrics => ({
  turns: 0,
  inputTokens: 0,
  outputTokens: 0,
  totalTokens: 0,
  totalDurationMs: 0,
  handoffCount: 0,
  toolMetrics: [],
});

const randomHex = (byteLength: number): string => {
  const bytes = crypto.getRandomValues(new Uint8Array(byteLength));
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join(
    "",
  );
};

const extractOrderId = (prompt: string): string =>
  prompt.match(/\bORD-\d+\b/i)?.[0]?.toUpperCase() ?? "ORD-10086";

const timestamp = (): string => new Date().toISOString();

let runSequence = 0;

export function useHarnessRuns() {
  const runs = ref<HarnessRun[]>(structuredClone(seedRuns));
  const selectedRunId = ref(runs.value[0]?.id ?? "");
  const filter = ref<RunFilter>("all");
  const timers = new Set<ReturnType<typeof setTimeout>>();

  const selectedRun = computed<HarnessRun>(() => {
    const match = runs.value.find((run) => run.id === selectedRunId.value);
    return match ?? runs.value[0] ?? structuredClone(seedRuns[0]!);
  });

  const filteredRuns = computed(() => {
    if (filter.value === "all") {
      return runs.value;
    }
    if (filter.value === "failed") {
      return runs.value.filter((run) => failedStatuses.includes(run.status));
    }
    return runs.value.filter((run) => run.status === filter.value);
  });

  const activeRun = computed(() =>
    runs.value.find((run) => run.status === "running"),
  );
  const isRunning = computed(() => activeRun.value !== undefined);

  const updateRun = (
    runId: string,
    updater: (current: HarnessRun) => HarnessRun,
  ): void => {
    const index = runs.value.findIndex((run) => run.id === runId);
    if (index < 0) {
      return;
    }
    runs.value.splice(index, 1, updater(runs.value[index]!));
  };

  const appendEvent = (
    runId: string,
    event: HarnessEvent,
    metrics?: Partial<RunMetrics>,
  ): void => {
    updateRun(runId, (run) => ({
      ...run,
      events: [...run.events, event],
      metrics: {
        ...run.metrics,
        ...metrics,
      },
    }));
  };

  const schedule = (delay: number, action: () => void): void => {
    const timer = setTimeout(() => {
      timers.delete(timer);
      action();
    }, delay);
    timers.add(timer);
  };

  const cancelTimers = (): void => {
    timers.forEach((timer) => clearTimeout(timer));
    timers.clear();
  };

  const selectRun = (id: string): void => {
    if (runs.value.some((run) => run.id === id)) {
      selectedRunId.value = id;
    }
  };

  const stopRun = (): void => {
    const active =
      selectedRun.value.status === "running"
        ? selectedRun.value
        : activeRun.value;
    if (!active) {
      return;
    }

    cancelTimers();
    const stoppedAt = timestamp();
    updateRun(active.id, (run) => ({
      ...run,
      status: "stopped",
      errorMessage: "运行已由用户停止",
      events: [
        ...run.events,
        {
          id: `evt_${randomHex(6)}`,
          kind: "error",
          title: "运行已停止",
          summary: "已取消尚未执行的本地模拟事件",
          status: "error",
          timestamp: stoppedAt,
          payload: { stopped_by: "user" },
        },
      ],
    }));
  };

  const newRun = (): string => {
    if (activeRun.value) {
      stopRun();
    } else {
      cancelTimers();
    }

    runSequence += 1;
    const createdAt = timestamp();
    const runId = `run_${Date.now().toString(16)}_${runSequence
      .toString(16)
      .padStart(2, "0")}`;
    const draft: HarnessRun = {
      id: runId,
      traceId: `trace_${randomHex(16)}`,
      title: "未命名运行",
      userInput: "",
      agent: "OrderSupportAgent",
      model: "qwen4-max",
      status: "idle",
      createdAt,
      events: [],
      metrics: emptyMetrics(),
    };

    runs.value.unshift(draft);
    selectedRunId.value = runId;
    filter.value = "all";
    return runId;
  };

  const createRun = (rawPrompt: string): string => {
    const prompt = rawPrompt.trim();
    if (!prompt) {
      throw new Error("Prompt is required");
    }

    if (activeRun.value) {
      stopRun();
    } else {
      cancelTimers();
    }

    runSequence += 1;
    const runId = `run_${Date.now().toString(16)}_${runSequence
      .toString(16)
      .padStart(2, "0")}`;
    const traceId = `trace_${randomHex(16)}`;
    const orderId = extractOrderId(prompt);
    const createdAt = timestamp();

    const run: HarnessRun = {
      id: runId,
      traceId,
      title: `运行 · ${prompt.slice(0, 28)}`,
      userInput: prompt,
      agent: "OrderSupportAgent",
      model: "qwen4-max",
      status: "running",
      createdAt,
      events: [
        {
          id: `evt_${randomHex(6)}`,
          kind: "input",
          title: "用户输入",
          summary: prompt,
          status: "completed",
          timestamp: createdAt,
          payload: {
            source: "Vue Prompt Composer",
            simulator: true,
          },
        },
      ],
      metrics: emptyMetrics(),
    };

    runs.value.unshift(run);
    selectedRunId.value = runId;
    filter.value = "all";

    schedule(350, () => {
      appendEvent(runId, {
        id: `evt_${randomHex(6)}`,
        kind: "guardrail",
        title: "Input Guardrail",
        summary: "输入安全检查通过，未命中高风险模式",
        status: "completed",
        timestamp: timestamp(),
        durationMs: 18,
        payload: {
          tripwire_triggered: false,
          output_info: { status: "ok" },
        },
      });
    });

    schedule(800, () => {
      appendEvent(runId, {
        id: `evt_${randomHex(6)}`,
        kind: "agent",
        title: "Agent 启动",
        summary: "OrderSupportAgent 已进入 SDK 原生 Agent Loop",
        status: "completed",
        timestamp: timestamp(),
        durationMs: 14,
        payload: {
          agent: "OrderSupportAgent",
          workflow: "workflow:OrderSupportAgent",
        },
      });
    });

    schedule(1250, () => {
      appendEvent(
        runId,
        {
          id: `evt_${randomHex(6)}`,
          kind: "llm",
          title: "Qwen 推理 · Turn 1",
          summary: "识别订单查询意图，决定调用订单状态工具",
          status: "completed",
          timestamp: timestamp(),
          durationMs: 1120,
          payload: {
            model: "qwen4-max",
            step_index: 1,
            decision: "call_tool",
            tool_name: "query_order_tool",
          },
        },
        {
          turns: 1,
          inputTokens: 268,
          totalTokens: 268,
          totalDurationMs: 1250,
        },
      );
    });

    schedule(1850, () => {
      appendEvent(runId, {
        id: `evt_${randomHex(6)}`,
        kind: "tool_call",
        title: "调用 query_order_tool",
        summary: "通过安全适配层查询老订单系统",
        status: "completed",
        timestamp: timestamp(),
        durationMs: 84,
        payload: {
          order_id: orderId,
          adapter: ["safe_tool", "asyncio.to_thread"],
          target: "legacy_query_order_status",
        },
      });
    });

    schedule(2450, () => {
      appendEvent(
        runId,
        {
          id: `evt_${randomHex(6)}`,
          kind: "tool_result",
          title: "工具返回",
          summary: "订单已发货，承运商为顺丰速运",
          status: "completed",
          timestamp: timestamp(),
          payload: {
            order_id: orderId,
            status: "SHIPPED",
            carrier: "SF-Express",
            tracking_no: "SF1438927650",
          },
        },
        {
          toolMetrics: [
            {
              toolName: "query_order_tool",
              calls: 1,
              errors: 0,
              totalDurationMs: 84,
            },
          ],
          totalDurationMs: 2450,
        },
      );
    });

    schedule(3150, () => {
      appendEvent(
        runId,
        {
          id: `evt_${randomHex(6)}`,
          kind: "llm",
          title: "Qwen 推理 · Turn 2",
          summary: "根据工具结果生成面向用户的最终回答",
          status: "completed",
          timestamp: timestamp(),
          durationMs: 700,
          payload: {
            model: "qwen4-max",
            step_index: 2,
            decision: "final_output",
          },
        },
        {
          turns: 2,
          inputTokens: 536,
          outputTokens: 164,
          totalTokens: 700,
          totalDurationMs: 3150,
        },
      );
    });

    schedule(3900, () => {
      const output =
        `订单 ${orderId} 已发货，当前由顺丰速运承运，` +
        "运单号为 SF1438927650。";
      appendEvent(
        runId,
        {
          id: `evt_${randomHex(6)}`,
          kind: "output",
          title: "最终输出",
          summary: output,
          status: "completed",
          timestamp: timestamp(),
          payload: {
            run_status: "completed",
            metrics_exported: true,
            trace_exported: true,
          },
        },
        {
          turns: 2,
          inputTokens: 536,
          outputTokens: 268,
          totalTokens: 804,
          totalDurationMs: 3900,
        },
      );
      updateRun(runId, (current) => ({
        ...current,
        status: "completed",
        errorMessage: undefined,
      }));
    });

    return runId;
  };

  const clearRun = (): void => {
    const current = selectedRun.value;
    if (current.status === "running") {
      cancelTimers();
    }
    updateRun(current.id, (run) => ({
      ...run,
      status: "idle",
      events: [],
      metrics: emptyMetrics(),
      errorMessage: undefined,
    }));
  };

  const rerun = (): string | undefined => {
    const prompt = selectedRun.value.userInput.trim();
    return prompt ? createRun(prompt) : undefined;
  };

  const dispose = (): void => {
    cancelTimers();
  };

  return {
    runs,
    selectedRunId,
    selectedRun,
    filter,
    filteredRuns,
    isRunning,
    selectRun,
    newRun,
    createRun,
    stopRun,
    clearRun,
    rerun,
    dispose,
  };
}
