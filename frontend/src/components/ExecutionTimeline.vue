<script setup lang="ts">
import { Inbox, TriangleAlert } from "lucide-vue-next";
import TimelineEvent from "./TimelineEvent.vue";
import type {
  HarnessEvent,
  RunStatus,
} from "../types/harness";

defineProps<{
  events: HarnessEvent[];
  runStatus: RunStatus;
  errorMessage?: string;
}>();
</script>

<template>
  <section class="timeline-section" aria-label="执行时间线">
    <div
      v-if="events.length > 0"
      class="timeline-list"
      role="log"
      aria-live="polite"
    >
      <TimelineEvent v-for="event in events" :key="event.id" :event="event" />
    </div>

    <div v-else class="timeline-empty">
      <Inbox :size="28" aria-hidden="true" />
      <h3>准备开始新的 Harness 运行</h3>
      <p>在下方输入任务，运行事件会按真实调用顺序显示在这里。</p>
    </div>

    <div v-if="errorMessage" class="run-error-message" role="alert">
      <TriangleAlert :size="17" aria-hidden="true" />
      <div>
        <strong>{{ runStatus === "stopped" ? "运行已停止" : "运行未完成" }}</strong>
        <p>{{ errorMessage }}</p>
      </div>
    </div>
  </section>
</template>
