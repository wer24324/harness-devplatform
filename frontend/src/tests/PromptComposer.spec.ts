import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import PromptComposer from "../components/PromptComposer.vue";

describe("PromptComposer", () => {
  it("submits with Enter and preserves Shift+Enter for a new line", async () => {
    const wrapper = mount(PromptComposer, {
      props: { running: false },
    });
    const textarea = wrapper.get("textarea");
    await textarea.setValue("查询订单 ORD-10086");

    await textarea.trigger("keydown", { key: "Enter", shiftKey: true });
    expect(wrapper.emitted("submit")).toBeUndefined();

    await textarea.trigger("keydown", { key: "Enter", shiftKey: false });
    expect(wrapper.emitted("submit")?.[0]).toEqual(["查询订单 ORD-10086"]);
    expect((textarea.element as HTMLTextAreaElement).value).toBe("");
  });

  it("rejects a whitespace-only prompt", async () => {
    const wrapper = mount(PromptComposer, {
      props: { running: false },
    });

    await wrapper.get("textarea").setValue("   ");
    await wrapper.get("form").trigger("submit");

    expect(wrapper.emitted("submit")).toBeUndefined();
  });

  it("emits stop while a run is active", async () => {
    const wrapper = mount(PromptComposer, {
      props: { running: true },
    });

    await wrapper.get('[aria-label="停止运行"]').trigger("click");

    expect(wrapper.emitted("stop")).toHaveLength(1);
  });
});
