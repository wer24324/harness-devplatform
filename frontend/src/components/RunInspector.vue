<script lang="ts">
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
</script>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from "vue";
import {
  Activity,
  ArrowDown,
  Bot,
  Check,
  Copy,
  Gauge,
  Route,
  ShieldCheck,
  X,
  Zap,
} from "lucide-vue-next";
import StatusBadge from "./StatusBadge.vue";
import type {
  HarnessRun,
  InspectorTab,
} from "../types/harness";

const props = defineProps<{
  run: HarnessRun;
  open: boolean;
}>();

defineEmits<{
  close: [];
}>();

const activeTab = ref<InspectorTab>("overview");
const copied = ref<string>();
const copyFailed = ref(false);
let copyTimer: ReturnType<typeof setTimeout> | undefined;

const tabs: {
  id: InspectorTab;
  label: string;
  icon: typeof Gauge;
}[] = [
  { id: "overview", label: "概览", icon: Gauge },
  { id: "trace", label: "Trace", icon: Activity },
  { id: "metrics", label: "指标", icon: Zap },
  { id: "chain", label: "链路", icon: Route },
];

const durationLabel = computed(() => {
  if (props.run.metrics.totalDurationMs < 1000) {
    return `${props.run.metrics.totalDurationMs} ms`;
  }
  return `${(props.run.metrics.totalDurationMs / 1000).toFixed(2)} s`;
});

const createdAtLabel = computed(() =>
  new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).format(new Date(props.run.createdAt)),
);

const copyText = async (key: string, value: string): Promise<void> => {
  try {
    await navigator.clipboard.writeText(value);
    copied.value = key;
    copyFailed.value = false;
    if (copyTimer) {
      clearTimeout(copyTimer);
    }
    copyTimer = setTimeout(() => {
      copied.value = undefined;
    }, 1600);
  } catch {
    copied.value = undefined;
    copyFailed.value = true;
  }
};

onBeforeUnmount(() => {
  if (copyTimer) {
    clearTimeout(copyTimer);
  }
});
</script>

<template>
  <aside
    class="run-inspector"
    :class="{ 'is-open': open }"
    aria-label="运行检查器"
  >
    <header class="inspector-header">
      <div>
        <p class="section-kicker">Run inspector</p>
        <div class="inspector-title-line">
          <h2>运行详情</h2>
          <StatusBadge :status="run.status" compact />
        </div>
      </div>
      <button
        class="icon-button inspector-close"
        type="button"
        title="关闭运行检查器"
        aria-label="关闭运行检查器"
        @click="$emit('close')"
      >
        <X :size="17" aria-hidden="true" />
      </button>
    </header>

    <div class="inspector-tabs" role="tablist" aria-label="运行检查视图">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        type="button"
        role="tab"
        :data-tab="tab.id"
        :aria-selected="activeTab === tab.id"
        :class="{ active: activeTab === tab.id }"
        @click="activeTab = tab.id"
      >
        <component :is="tab.icon" :size="14" aria-hidden="true" />
        <span>{{ tab.label }}</span>
      </button>
    </div>

    <div class="inspector-content">
      <section v-if="activeTab === 'overview'" class="inspector-panel">
        <div class="overview-status">
          <div class="overview-agent-icon" aria-hidden="true">
            <Bot :size="20" />
          </div>
          <div>
            <strong>{{ run.agent }}</strong>
            <p>{{ run.model }} · Local Simulator</p>
          </div>
        </div>

        <div class="metric-grid">
          <div>
            <span>运行时长</span>
            <strong>{{ durationLabel }}</strong>
          </div>
          <div>
            <span>推理轮次</span>
            <strong>{{ run.metrics.turns }}</strong>
          </div>
          <div>
            <span>Token</span>
            <strong>{{ run.metrics.totalTokens }}</strong>
          </div>
          <div>
            <span>工具错误</span>
            <strong>
              {{
                run.metrics.toolMetrics.reduce(
                  (total, metric) => total + metric.errors,
                  0,
                )
              }}
            </strong>
          </div>
        </div>

        <div class="inspector-section">
          <h3>上下文</h3>
          <dl class="detail-list">
            <div>
              <dt>创建时间</dt>
              <dd>{{ createdAtLabel }}</dd>
            </div>
            <div>
              <dt>模型</dt>
              <dd>{{ run.model }}</dd>
            </div>
            <div>
              <dt>Handoffs</dt>
              <dd>{{ run.metrics.handoffCount }}</dd>
            </div>
          </dl>
        </div>

        <div class="simulator-notice">
          <ShieldCheck :size="16" aria-hidden="true" />
          <div>
            <strong>前端模拟边界</strong>
            <p>本页面不向模型服务发送请求，也不读取任何 API Key。</p>
          </div>
        </div>
      </section>

      <section v-else-if="activeTab === 'trace'" class="inspector-panel">
        <div class="inspector-section identifiers">
          <h3>运行标识</h3>
          <div class="identifier-row">
            <div>
              <span>Run ID</span>
              <code>{{ run.id }}</code>
            </div>
            <button
              class="icon-button small"
              type="button"
              title="复制 Run ID"
              aria-label="复制 Run ID"
              @click="copyText('run', run.id)"
            >
              <Check v-if="copied === 'run'" :size="14" aria-hidden="true" />
              <Copy v-else :size="14" aria-hidden="true" />
            </button>
          </div>
          <div class="identifier-row">
            <div>
              <span>Trace ID</span>
              <code>{{ run.traceId }}</code>
            </div>
            <button
              class="icon-button small"
              type="button"
              title="复制 Trace ID"
              aria-label="复制 Trace ID"
              @click="copyText('trace', run.traceId)"
            >
              <Check v-if="copied === 'trace'" :size="14" aria-hidden="true" />
              <Copy v-else :size="14" aria-hidden="true" />
            </button>
          </div>
        </div>

        <div class="inspector-section">
          <h3>Span 列表</h3>
          <ol class="trace-list">
            <li v-for="event in run.events" :key="event.id">
              <span
                class="trace-status"
                :class="`trace-${event.status}`"
                aria-hidden="true"
              ></span>
              <div>
                <strong>{{ event.title }}</strong>
                <span>{{ event.durationMs ?? 0 }} ms</span>
              </div>
            </li>
          </ol>
        </div>
      </section>

      <section v-else-if="activeTab === 'metrics'" class="inspector-panel">
        <div class="metric-stack">
          <div>
            <span>Input tokens</span>
            <strong>{{ run.metrics.inputTokens }}</strong>
          </div>
          <div>
            <span>Output tokens</span>
            <strong>{{ run.metrics.outputTokens }}</strong>
          </div>
          <div>
            <span>Total tokens</span>
            <strong>{{ run.metrics.totalTokens }}</strong>
          </div>
          <div>
            <span>Total duration</span>
            <strong>{{ durationLabel }}</strong>
          </div>
        </div>

        <div class="inspector-section">
          <h3>工具健康度</h3>
          <div v-if="run.metrics.toolMetrics.length" class="tool-metric-list">
            <article
              v-for="tool in run.metrics.toolMetrics"
              :key="tool.toolName"
              class="tool-metric-row"
            >
              <div>
                <strong>{{ tool.toolName }}</strong>
                <span>{{ tool.totalDurationMs }} ms</span>
              </div>
              <dl>
                <div>
                  <dt>调用</dt>
                  <dd>{{ tool.calls }}</dd>
                </div>
                <div>
                  <dt>错误</dt>
                  <dd>{{ tool.errors }}</dd>
                </div>
              </dl>
            </article>
          </div>
          <p v-else class="inspector-empty-text">本次运行没有工具调用。</p>
        </div>
      </section>

      <section v-else class="inspector-panel chain-panel">
        <div class="chain-heading">
          <div>
            <h3>完整调用链路</h3>
            <p>模拟边界之后对应当前 Python Harness 的真实执行结构。</p>
          </div>
          <button
            class="copy-chain-button"
            type="button"
            aria-label="复制完整调用链路"
            @click="copyText('chain', invocationChain.join('\n→ '))"
          >
            <Check v-if="copied === 'chain'" :size="15" aria-hidden="true" />
            <Copy v-else :size="15" aria-hidden="true" />
            <span>{{ copied === "chain" ? "已复制" : "复制" }}</span>
          </button>
        </div>

        <p v-if="copyFailed" class="copy-error" role="alert">
          浏览器未允许访问剪贴板
        </p>

        <ol class="invocation-chain">
          <li v-for="(node, index) in invocationChain" :key="node">
            <div
              class="chain-node"
              :class="{ 'simulator-node': index === 1 }"
            >
              <span class="chain-index">{{ index + 1 }}</span>
              <div>
                <strong>{{ node }}</strong>
                <span v-if="index === 1">前端模拟边界</span>
              </div>
            </div>
            <ArrowDown
              v-if="index < invocationChain.length - 1"
              :size="14"
              aria-hidden="true"
            />
          </li>
        </ol>
      </section>
    </div>
  </aside>
</template>
