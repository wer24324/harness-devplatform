<script setup lang="ts">
import { computed, nextTick, ref } from "vue";
import {
  Bot,
  ChevronDown,
  CircleStop,
  Paperclip,
  Send,
  ShieldCheck,
  Sparkles,
} from "lucide-vue-next";

const props = defineProps<{
  running: boolean;
}>();

const emit = defineEmits<{
  submit: [prompt: string];
  stop: [];
}>();

const prompt = ref("");
const textarea = ref<HTMLTextAreaElement>();
const canSubmit = computed(
  () => !props.running && prompt.value.trim().length > 0,
);

const resize = (): void => {
  if (!textarea.value) {
    return;
  }
  textarea.value.style.height = "auto";
  textarea.value.style.height = `${Math.min(textarea.value.scrollHeight, 112)}px`;
};

const submit = (): void => {
  if (props.running) {
    emit("stop");
    return;
  }

  const value = prompt.value.trim();
  if (!value) {
    return;
  }

  emit("submit", value);
  prompt.value = "";
  void nextTick(resize);
};

const handleKeydown = (event: KeyboardEvent): void => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    submit();
  }
};
</script>

<template>
  <div class="composer-shell">
    <form class="prompt-composer" @submit.prevent="submit">
      <textarea
        ref="textarea"
        v-model="prompt"
        rows="1"
        :disabled="running"
        aria-label="输入 Harness 任务"
        placeholder="输入任务，观察 Harness 的完整执行链路"
        @input="resize"
        @keydown="handleKeydown"
      ></textarea>

      <div class="composer-toolbar">
        <div class="composer-options">
          <button
            class="composer-icon-button"
            type="button"
            title="添加附件"
            aria-label="添加附件"
          >
            <Paperclip :size="16" aria-hidden="true" />
          </button>

          <button class="composer-option" type="button">
            <Bot :size="15" aria-hidden="true" />
            <span>单 Agent</span>
            <ChevronDown :size="13" aria-hidden="true" />
          </button>

          <button class="composer-option permission-option" type="button">
            <ShieldCheck :size="15" aria-hidden="true" />
            <span>完整访问</span>
            <ChevronDown :size="13" aria-hidden="true" />
          </button>
        </div>

        <div class="composer-submit-group">
          <span class="simulation-pill">
            <Sparkles :size="13" aria-hidden="true" />
            前端模拟
          </span>
          <button class="model-button" type="button">
            <span class="model-mark">Q</span>
            <span>qwen4-max</span>
            <ChevronDown :size="13" aria-hidden="true" />
          </button>
          <button
            v-if="running"
            class="submit-button stop"
            type="button"
            title="停止运行"
            aria-label="停止运行"
            @click="emit('stop')"
          >
            <CircleStop :size="18" aria-hidden="true" />
          </button>
          <button
            v-else
            class="submit-button"
            type="submit"
            title="发送任务"
            aria-label="发送任务"
            :disabled="!canSubmit"
          >
            <Send :size="18" aria-hidden="true" />
          </button>
        </div>
      </div>
    </form>
  </div>
</template>
