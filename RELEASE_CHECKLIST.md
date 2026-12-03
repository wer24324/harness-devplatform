# agent-harness-scaffold 开源发布准备 — A–K 检查表报告

> 依据 `oss-release-prep` skill 的 `references/release-checklist.md` 逐项核对。
> 项目根：`src/github-repos/agent-harness-scaffold/`。提交：`ecbbf29`（main）。

## 验证摘要（全部为实际执行结果）

| 验证 | 命令 | 结果 |
|---|---|---|
| 单元测试 | `uv run --locked pytest -q` | `3 passed in 0.17s` |
| Lint | `uv run --locked ruff check src tests` | `All checks passed!` |
| 构建 | `uv build` | sdist + wheel 成功 |
| 主页自测 | playwright (Chrome, 无头) | `14/14 passed` |
| 密钥扫描 | `rg "sk-…\|ghp_\|…\|/Users/"` | 零命中 |
| Git | `git init -b main` + commit | `ecbbf29`，工作树干净 |

---

## 检查表

### A. LICENSE
- [x] `LICENSE`（MIT, `Copyright (c) 2026 xsoway`）已创建，与相邻已发布项目 oss-release-prep 同款。
- 证据：`git show HEAD:LICENSE`；wheel 内含 `dist-info/licenses/LICENSE`。

### B. .gitattributes
- [x] 已创建：`* text=auto eol=lf` + 各类型（`.py/.md/.html/.sh` 等）。
- 证据：`git show HEAD:.gitattributes`。

### C. README（双语言，结构镜像）
- [x] `README.md`（英文 15.7KB）+ `README.zh-CN.md`（中文 15.5KB）。
- [x] 顶部互指切换链接（EN ↔ 中文），章节结构镜像对齐。
- [x] 内容全部取自仓库真实事实：`settings` 默认值（`gpt-4.1-mini`/`max_turns=10`/`timeout=60s`）、`RunStatus` 五态、`BLOCKED_PATTERNS`、测试数 3、目录树、真实命令。
- [x] 安全原则章节明示：仓库无密钥、凭据仅从 `.env` 读取、`.env` 被 git 忽略、示例为占位符。
- 证据：`README.md` / `README.zh-CN.md` diff 后内容.

### D. 宣传页 index.html
- [x] 参照 https://xsoway.github.io/obsidian-ai-vault-scaffold/ 的 gruvbox-material 黑金风格（`#1d2021` 底 / `#d79921` 金）。
- [x] 中英双语切换（localStorage 记忆）、hero 打字终端、5 节点流水线循环高亮、可展开目录树（真实结构）、实时时钟、4 强调色 Tweaks、scroll-reveal。
- [x] 无头浏览器自测 **14/14**：console 零报错、深底 `rgb(29,32,33)`、金色 `#d79921`、默认 zh / 切 EN 生效、打字完结有静态光标、切语言重播、目录树可展开收起、无 `undefined`/`NaN`、时钟与本地一致（`16:06:56`=本地）、流水线高亮循环、窄屏 380px `scrollWidth=380 ≤ 380` 无横向溢出、页面无 `/Users/` 绝对路径、无 sk- 真 key。
- 修复记录：重构目录树渲染（children 容器嵌套，修掉点击失效）、修掉重复 `id="pipeline"`、打字终端改 session-token 重播（切语言不再中断）、窄屏 table 横向溢出加 `overflow-x:auto` 降级。
- 证据：`index.html`（39KB）+ 自测脚本输出（见上表）。

### E. 敏感信息扫描
- [x] `rg -n "sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bap]-|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|/Users/"` → **零命中**。
- [x] `.env` 不存在；`.gitignore` 含 `.env`/`logs/`/`dist/`；`git ls-files` 确认不含这三类。
- [x] `.env.example` 唯一占位 `OPENAI_API_KEY=sk-your-key-here`（红线合规，未改动）。
- [x] README 中的维护者邮箱 `xulanzhong521@gmail.com` 为公开维护者惯例（oss-release-prep 同款），人工判定放行。
- 证据：扫描退出码 1（无匹配）；`git diff --cached --name-only` 无 `.env`/`dist`/`logs`。

### F. Git 远程 / 推送 ⚠️ 未执行
- [ ] **未执行**：需要用户显式授权（仓库尚不存在）。
- 待用户授权后执行：
  ```bash
  gh repo create agent-harness-scaffold --public --source=. --push --description "Scaffold for production-grade agent harnesses: single-loop, hooks, guardrails, observability"
  ```
  或手动创建后：
  ```bash
  git remote add origin git@github.com:xsoway/agent-harness-scaffold.git
  git push -u origin main
  ```

### G. GitHub About / topics ⚠️ 未执行
- [ ] **未执行**（需仓库存在）。
- 建议 topics：`ai` `llm` `agent` `harness` `openai-agents-sdk` `observability` `scaffold`。

### H. GitHub Discussions ⚠️ 未执行
- [ ] **未执行**（需仓库存在）。
- 仓库设置 → Features → 开启 Discussions。主页 footer 已含 `/discussions` 链接，开启后即生效。

### I. About Website 链接 ⚠️ 未执行
- [ ] **未执行**（需仓库 + Pages 存在）。
- 主页链接现指向 `https://github.com/xsoway/agent-harness-scaffold`（占位约定，仓库未创建）。
- 发布后二选一：
  - GitHub Pages：仓库根 `index.html` 直接可用，About Website 填 `https://xsoway.github.io/agent-harness-scaffold/`；
  - 或 About Website 填该仓库 URL。

### J. 发布资产
- [x] `uv build` → `dist/agent_harness_scaffold-0.1.0.tar.gz`（144KB）+ `dist/agent_harness_scaffold-0.1.0-py3-none-any.whl`（21KB）。
- [x] sdist 内容齐全（源码 + LICENSE + 双 README + index.html + uv.lock + .env.example + docs），wheel 含 package + LICENSE，两包密钥扫描均 clean。
- [x] 首次发布前建议在 PyPI（或内部 index）实际 `uv publish` 验证元数据 —— 可由用户决定是否发布到公开 PyPI。

### K. CI / 持续集成 ⚠️ 未包含
- [ ] 仓库无 CI 配置（原项目未含 `.github/workflows`）。
- 建议（发布后新增）：
  ```yaml
  # .github/workflows/ci.yml
  on: [push, pull_request]
  jobs:
    ci:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - uses: astral-sh/setup-uv@v5
        - run: uv sync --locked --extra dev
        - run: uv run --locked ruff check src tests
        - run: uv run --locked pytest -q
        - run: uv build
  ```

---

## 遗留说明（发布后约定）

1. **`uv sync` 与 dev 组**：pyproject 的 dev 依赖在 optional group，纯 `uv sync` 不装 pytest/ruff；系统 PATH 的 pytest（Python 3.10 + deepeval 插件）会被捡到导致崩溃。验证请用 `uv sync --locked --extra dev`。README 的安装段写的是 `uv sync`（对纯使用者正确）；若希望 README 命令一跑就含 lint/test，可改 `uv sync --extra dev` —— 未改动，保持对最小使用者友好。
2. **主页 GitHub 链接**：`github.com/xsoway/agent-harness-scaffold` 为占位约定，仓库创建后即真实有效；footer 的 Discussions 链接同理。
3. **`main.py` 无 key 行为**：无 `OPENAI_API_KEY` 时 demo 运行会报 error 状态（README FAQ 已说明），属预期，未改代码。

## 复盘结论

- 发布工件（A/B/C/D/E/J）全部完成并验证；F/G/H/I/K 属仓库创建后的 GitHub 侧动作，未授权不执行，命令已备好。
- 过程中实际修复了三类真实问题：① ruff 7 项 lint 中 4 项为 Python 3.11+ 现代写法（UTC/TimeoutError/collections.abc）+ 3 项为有意设计（`@safe_tool` 盲捕、ClassVar）加 noqa 与中文注释保留；② 主页 JS 两个真 BUG（目录树 children 未挂载导致点击失效、重复 `id="pipeline"`）＋打字终端切语言中断；③ 窄屏 380px 横向溢出（table 固有宽度 575px + glow-orb）。
- 依赖锁定：先前无 `uv.lock`，README 却写 `--locked` 命令 → 已生成并提交，构建链路自此可复现。