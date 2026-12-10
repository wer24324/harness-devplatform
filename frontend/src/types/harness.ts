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

export type EventStatus = "pending" | "running" | "completed" | "error";

export interface HarnessEvent {
  id: string;
  kind: EventKind;
  title: string;
  summary: string;
  status: EventStatus;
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
