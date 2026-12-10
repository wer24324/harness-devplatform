import { mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";
import RunInspector from "../components/RunInspector.vue";
import { seedRuns } from "../data/seedRuns";

describe("RunInspector", () => {
  it("switches tabs and copies the complete invocation chain", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText },
    });
    const wrapper = mount(RunInspector, {
      props: { run: seedRuns[0]!, open: true },
    });

    await wrapper.get('[data-tab="metrics"]').trigger("click");
    expect(wrapper.text()).toContain("804");
    expect(wrapper.text()).toContain("query_order_tool");

    await wrapper.get('[data-tab="chain"]').trigger("click");
    expect(wrapper.text()).toContain("HarnessRunner.execute");
    await wrapper.get('[aria-label="复制完整调用链路"]').trigger("click");

    expect(writeText).toHaveBeenCalledWith(
      expect.stringContaining("legacy_query_order_status"),
    );
    expect(wrapper.text()).toContain("已复制");
  });

  it("shows trace identifiers and lifecycle spans", async () => {
    const wrapper = mount(RunInspector, {
      props: { run: seedRuns[0]!, open: true },
    });

    await wrapper.get('[data-tab="trace"]').trigger("click");

    expect(wrapper.text()).toContain("trace_a6d924f18a7643d8bcf53ce356bff22e");
    expect(wrapper.text()).toContain("Qwen 推理 · Turn 1");
    expect(wrapper.text()).toContain("最终输出");
  });
});
