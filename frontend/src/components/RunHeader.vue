<script setup lang="ts">
import {
  Menu,
  PanelRightOpen,
  RotateCcw,
  Square,
  Trash2,
} from "lucide-vue-next";
import StatusBadge from "./StatusBadge.vue";
import type { HarnessRun } from "../types/harness";

defineProps<{
  run: HarnessRun;
}>();

const emit = defineEmits<{
  "toggle-sidebar": [];
  "toggle-inspector": [];
  rerun: [];
  stop: [];
  clear: [];
}>();
</script>

<template>
  <header class="run-header">
    <button
      class="icon-button mobile-only"
      type="button"
      title="打开运行记录"
      aria-label="打开运行记录"
      @click="emit('toggle-sidebar')"
    >
      <Menu :size="18" aria-hidden="true" />
    </button>

    <div class="run-heading">
      <div class="run-heading-line">
        <h2>{{ run.title }}</h2>
        <StatusBadge :status="run.status" />
      </div>
      <div class="run-context">
        <span>{{ run.agent }}</span>
        <span class="context-divider" aria-hidden="true"></span>
        <span>{{ run.model }}</span>
        <span class="context-divider" aria-hidden="true"></span>
        <span class="simulation-label">前端模拟</span>
      </div>
    </div>

    <div class="run-header-actions">
      <button
        v-if="run.status === 'running'"
        class="icon-button"
        type="button"
        title="停止运行"
        aria-label="停止运行"
        @click="emit('stop')"
      >
        <Square :size="16" aria-hidden="true" />
      </button>
      <button
        v-else
        class="icon-button"
        type="button"
        title="重新运行"
        aria-label="重新运行"
        @click="emit('rerun')"
      >
        <RotateCcw :size="16" aria-hidden="true" />
      </button>
      <button
        class="icon-button"
        type="button"
        title="清空当前运行"
        aria-label="清空当前运行"
        @click="emit('clear')"
      >
        <Trash2 :size="16" aria-hidden="true" />
      </button>
      <button
        class="icon-button inspector-toggle"
        type="button"
        title="打开运行检查器"
        aria-label="打开运行检查器"
        @click="emit('toggle-inspector')"
      >
        <PanelRightOpen :size="17" aria-hidden="true" />
      </button>
    </div>
  </header>
</template>
