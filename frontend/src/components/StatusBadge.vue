<script setup lang="ts">
import { computed } from "vue";
import {
  CircleCheck,
  CircleDashed,
  CircleStop,
  CircleX,
  ClockAlert,
  LoaderCircle,
  ShieldAlert,
} from "lucide-vue-next";
import { statusLabels, type RunStatus } from "../types/harness";

const props = withDefaults(
  defineProps<{
    status: RunStatus;
    compact?: boolean;
  }>(),
  {
    compact: false,
  },
);

const icon = computed(() => {
  const icons = {
    idle: CircleDashed,
    running: LoaderCircle,
    completed: CircleCheck,
    guardrail_tripped: ShieldAlert,
    timeout: ClockAlert,
    error: CircleX,
    stopped: CircleStop,
  };
  return icons[props.status];
});
</script>

<template>
  <span
    class="status-badge"
    :class="[`status-${status}`, { compact }]"
    :title="statusLabels[status]"
  >
    <component
      :is="icon"
      :size="compact ? 12 : 14"
      :class="{ spinning: status === 'running' }"
      aria-hidden="true"
    />
    <span>{{ statusLabels[status] }}</span>
  </span>
</template>
