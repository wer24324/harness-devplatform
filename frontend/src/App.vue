<script setup lang="ts">
import { onBeforeUnmount, ref } from "vue";
import ExecutionTimeline from "./components/ExecutionTimeline.vue";
import GlobalRail from "./components/GlobalRail.vue";
import PromptComposer from "./components/PromptComposer.vue";
import RunHeader from "./components/RunHeader.vue";
import RunInspector from "./components/RunInspector.vue";
import RunSidebar from "./components/RunSidebar.vue";
import { useHarnessRuns } from "./composables/useHarnessRuns";

const sidebarOpen = ref(false);
const inspectorOpen = ref(false);

const {
  selectedRunId,
  selectedRun,
  filter,
  filteredRuns,
  isRunning,
  selectRun,
  newRun,
  createRun,
  clearRun,
  rerun,
  stopRun,
  dispose,
} = useHarnessRuns();

const selectAndClose = (id: string): void => {
  selectRun(id);
  sidebarOpen.value = false;
};

const submitPrompt = (prompt: string): void => {
  createRun(prompt);
  sidebarOpen.value = false;
};

onBeforeUnmount(dispose);
</script>

<template>
  <div class="app-shell">
    <GlobalRail />

    <RunSidebar
      :class="{ 'is-open': sidebarOpen }"
      :runs="filteredRuns"
      :selected-run-id="selectedRunId"
      :filter="filter"
      @select="selectAndClose"
      @create="newRun"
      @update:filter="filter = $event"
    />

    <main class="workspace">
      <RunHeader
        :run="selectedRun"
        @toggle-sidebar="sidebarOpen = !sidebarOpen"
        @toggle-inspector="inspectorOpen = !inspectorOpen"
        @rerun="rerun"
        @stop="stopRun"
        @clear="clearRun"
      />

      <ExecutionTimeline
        :events="selectedRun.events"
        :run-status="selectedRun.status"
        :error-message="selectedRun.errorMessage"
      />

      <PromptComposer
        :running="isRunning"
        @submit="submitPrompt"
        @stop="stopRun"
      />
    </main>

    <RunInspector
      :run="selectedRun"
      :open="inspectorOpen"
      @close="inspectorOpen = false"
    />

    <button
      v-if="sidebarOpen || inspectorOpen"
      class="panel-backdrop"
      type="button"
      aria-label="关闭面板"
      @click="
        sidebarOpen = false;
        inspectorOpen = false;
      "
    ></button>
  </div>
</template>
