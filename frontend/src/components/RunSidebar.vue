<script setup lang="ts">
import { Plus, Search, Workflow } from "lucide-vue-next";
import StatusBadge from "./StatusBadge.vue";
import type { HarnessRun, RunFilter } from "../types/harness";

defineProps<{
  runs: HarnessRun[];
  selectedRunId: string;
  filter: RunFilter;
}>();

const emit = defineEmits<{
  select: [id: string];
  create: [];
  "update:filter": [filter: RunFilter];
}>();

const filters: { value: RunFilter; label: string }[] = [
  { value: "all", label: "全部" },
  { value: "running", label: "运行中" },
  { value: "completed", label: "已完成" },
  { value: "failed", label: "异常" },
];

const timeLabel = (value: string): string =>
  new Intl.DateTimeFormat("zh-CN", {
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(new Date(value));
</script>

<template>
  <aside class="run-sidebar" aria-label="运行记录">
    <header class="run-sidebar-header">
      <div>
        <p class="section-kicker">Agent Harness</p>
        <h1>运行工作台</h1>
      </div>
      <button
        class="icon-button quiet"
        type="button"
        title="搜索运行"
        aria-label="搜索运行"
      >
        <Search :size="17" aria-hidden="true" />
      </button>
    </header>

    <button class="new-run-button" type="button" @click="emit('create')">
      <Plus :size="17" aria-hidden="true" />
      <span>新建运行</span>
    </button>

    <div class="run-filters" aria-label="运行状态筛选">
      <button
        v-for="item in filters"
        :key="item.value"
        type="button"
        :class="{ active: filter === item.value }"
        :aria-pressed="filter === item.value"
        @click="emit('update:filter', item.value)"
      >
        {{ item.label }}
      </button>
    </div>

    <div class="run-list">
      <p class="run-list-label">最近运行</p>

      <button
        v-for="run in runs"
        :key="run.id"
        class="run-list-item"
        :class="{ selected: run.id === selectedRunId }"
        type="button"
        :data-run-id="run.id"
        @click="emit('select', run.id)"
      >
        <span class="run-list-icon" aria-hidden="true">
          <Workflow :size="15" />
        </span>
        <span class="run-list-content">
          <span class="run-list-title">{{ run.title }}</span>
          <span class="run-list-meta">
            <span>{{ run.agent }}</span>
            <span>{{ timeLabel(run.createdAt) }}</span>
          </span>
          <StatusBadge :status="run.status" compact />
        </span>
      </button>

      <div v-if="runs.length === 0" class="sidebar-empty">
        当前筛选条件下没有运行记录
      </div>
    </div>
  </aside>
</template>
