<script setup lang="ts">
import {
  Activity,
  Boxes,
  CircleHelp,
  LayoutDashboard,
  Settings,
  Workflow,
} from "lucide-vue-next";

const destinations = [
  { label: "工作台", icon: LayoutDashboard, active: false },
  { label: "Harness", icon: Workflow, active: true },
  { label: "Trace", icon: Activity, active: false },
  { label: "设置", icon: Settings, active: false },
];
</script>

<template>
  <nav class="global-rail" aria-label="主导航">
    <button class="brand-mark" type="button" title="Agent Harness">
      <Boxes :size="20" aria-hidden="true" />
      <span class="sr-only">Agent Harness</span>
    </button>

    <div class="global-destinations">
      <button
        v-for="destination in destinations"
        :key="destination.label"
        class="global-destination"
        :class="{ active: destination.active }"
        type="button"
        :title="destination.label"
        :aria-label="destination.label"
        :aria-current="destination.active ? 'page' : undefined"
      >
        <component :is="destination.icon" :size="19" aria-hidden="true" />
        <span>{{ destination.label }}</span>
      </button>
    </div>

    <button
      class="global-help"
      type="button"
      title="帮助"
      aria-label="帮助"
    >
      <CircleHelp :size="18" aria-hidden="true" />
    </button>
  </nav>
</template>
