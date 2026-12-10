<script setup lang="ts">
import { computed, ref } from "vue";
import { ChevronRight } from "lucide-vue-next";

const props = withDefaults(
  defineProps<{
    payload: Record<string, unknown>;
    label?: string;
  }>(),
  {
    label: "查看数据",
  },
);

const expanded = ref(false);
const formattedPayload = computed(() => JSON.stringify(props.payload, null, 2));
</script>

<template>
  <div class="payload-viewer">
    <button
      class="payload-toggle"
      type="button"
      :aria-expanded="expanded"
      @click="expanded = !expanded"
    >
      <ChevronRight
        :size="14"
        :class="{ rotated: expanded }"
        aria-hidden="true"
      />
      <span>{{ label }}</span>
    </button>
    <pre v-if="expanded" class="payload-code">{{ formattedPayload }}</pre>
  </div>
</template>
