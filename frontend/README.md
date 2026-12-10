# Agent Harness Console

基于 Vue 3、TypeScript 和 Vite 的 Agent Harness 运行工作台。页面参考
jiuwenswarm 的操作台布局，展示运行历史、Harness 生命周期事件、工具调用、
Trace、Metrics 和完整调用链。

## 本地运行

要求 Node.js 22.12 或更高版本。仓库提供了 `.nvmrc`：

```bash
cd frontend
nvm use
npm install
npm run dev
```

开发服务器默认显示在 Vite 输出的本地地址，例如：

```text
http://127.0.0.1:5173/
```

## 测试与构建

```bash
cd frontend
npm test
npm run build
```

生产构建输出到 `frontend/dist/`。

## 页面能力

- 查看完成、护栏拦截、超时和工具失败等运行样例。
- 按全部、运行中、已完成和异常筛选运行。
- 展开 Input Guardrail、LLM、Tool 和 Final Output 的结构化载荷。
- 输入任务并观察本地模拟事件按顺序推进。
- 停止、清空和重新运行任务。
- 查看 Overview、Trace、Metrics 和完整调用链。
- 复制 Run ID、Trace ID 和调用链。
- 在桌面、平板和手机尺寸下使用侧栏与检查器。

## 当前调用链

页面展示的完整链路为：

```text
Vue Prompt Composer
-> Local Run Simulator
-> Input Guardrail
-> HarnessRunner.execute
-> AgentRegistry / OrderSupportAgent
-> Qwen qwen4-max / Turn 1
-> query_order_tool
-> safe_tool
-> asyncio.to_thread
-> legacy_query_order_status
-> Qwen qwen4-max / Turn 2
-> Final Output
-> RunMetrics
-> Trace JSONL
```

其中 `Vue Prompt Composer -> Local Run Simulator` 是当前前端原型的模拟
边界。其后的节点对应现有 Python Harness 的真实结构。

## 安全边界

当前页面是纯前端实现：

- 不调用 Python Harness。
- 不调用阿里云 DashScope。
- 不需要 API Key。
- 不读取 `.env`。
- 不在浏览器请求、构建产物或源码中保存任何真实凭据。

后续接入真实服务时，应在服务端提供 REST 或 WebSocket API，由服务端读取
环境变量并调用 `HarnessRunner.execute()`。Vue 只消费脱敏后的运行事件，
不能把阿里云或其他模型服务的 Key 放入前端环境变量、源码或浏览器请求。

## 真实服务接入边界

建议保留当前 `useHarnessRuns()` 对外接口，将内部本地定时器替换为服务端
事件适配器：

```text
PromptComposer
-> POST /api/runs
-> Harness API
-> HarnessRunner.execute()
-> SSE/WebSocket event stream
-> useHarnessRuns event adapter
-> ExecutionTimeline / RunInspector
```

这样页面组件无需了解模型供应商，Key 也始终只存在于服务端。
