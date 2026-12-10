<script setup lang="ts">
import { computed } from "vue";
import {
  Bot,
  BrainCircuit,
  CircleAlert,
  CircleCheck,
  MessageSquareText,
  ShieldCheck,
  Wrench,
} from "lucide-vue-next";
import PayloadViewer from "./PayloadViewer.vue";
import type { HarnessEvent } from "../types/harness";

const props = defineProps<{
  event: HarnessEvent;
}>();

const icon = computed(() => {
  const icons = {
    input: MessageSquareText,
    guardrail: ShieldCheck,
    agent: Bot,
    llm: BrainCircuit,
    tool_call: Wrench,
    tool_result: CircleCheck,
    output: MessageSquareText,
    error: CircleAlert,
  };
  return icons[props.event.kind];
});

const payloadLabel = computed(() => {
  if (props.event.kind === "tool_call") {
    return "查看参数";
  }
  if (props.event.kind === "tool_result") {
    return "查看结果";
  }
  return "查看数据";
});

const timeLabel = computed(() =>
  new Intl.DateTimeFormat("zh-CN", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).format(new Date(props.event.timestamp)),
);
</script>

<template>
  <article
    class="timeline-event"
    :class="[`event-${event.kind}`, `event-status-${event.status}`]"
  >
    <div class="timeline-marker" aria-hidden="true">
      <component :is="icon" :size="16" />
    </div>

    <div class="timeline-event-body">
      <header class="timeline-event-header">
        <div>
          <h3>{{ event.title }}</h3>
          <p>{{ event.summary }}</p>
        </div>
        <div class="event-meta">
          <time :datetime="event.timestamp">{{ timeLabel }}</time>
          <span v-if="event.durationMs !== undefined">
            {{ event.durationMs }} ms
          </span>
        </div>
      </header>

      <PayloadViewer
        v-if="event.payload"
        :payload="event.payload"
        :label="payloadLabel"
      />
    </div>
  </article>
</template>
