import { mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";
import App from "../App.vue";

describe("App", () => {
  it("renders the default run and switches run history", async () => {
    const wrapper = mount(App);

    expect(wrapper.text()).toContain("查询 ORD-10086 物流状态");
    expect(wrapper.text()).toContain("query_order_tool");
    expect(wrapper.text()).toContain("SF-Express");

    await wrapper.get('[data-run-id="run_demo_guardrail"]').trigger("click");

    expect(wrapper.text()).toContain("护栏拦截");
    expect(wrapper.text()).toContain("敏感凭据");
  });

  it("expands structured tool arguments", async () => {
    const wrapper = mount(App);
    const toggle = wrapper
      .findAll("button")
      .find((button) => button.text().includes("查看参数"));

    expect(toggle).toBeDefined();
    await toggle!.trigger("click");

    expect(wrapper.text()).toContain('"order_id": "ORD-10086"');
  });

  it("creates and completes a simulated run from the composer", async () => {
    vi.useFakeTimers();
    const wrapper = mount(App);
    await wrapper.get("textarea").setValue("帮我查一下订单 ORD-10086");

    await wrapper.get("form").trigger("submit");
    expect(wrapper.text()).toContain("运行中");

    await vi.runAllTimersAsync();
    await wrapper.vm.$nextTick();

    expect(wrapper.text()).toContain("订单 ORD-10086 已发货");
  });

  it("exposes the operational regions and labeled icon actions", () => {
    const wrapper = mount(App);

    expect(wrapper.find("nav[aria-label='主导航']").exists()).toBe(true);
    expect(wrapper.find("aside[aria-label='运行记录']").exists()).toBe(true);
    expect(wrapper.find("main").exists()).toBe(true);
    expect(wrapper.find("aside[aria-label='运行检查器']").exists()).toBe(true);
    expect(wrapper.findAll("button[aria-label]").length).toBeGreaterThan(8);
  });
});
