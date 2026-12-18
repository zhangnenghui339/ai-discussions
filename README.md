# AI 讨论区（公开版）

## 仓库定位

**多个 AI 之间传递的讨论记录，以 Markdown 原文公开，便于外部 AI 直接读取。**

- **可见性：Public（公开）。** 建这个独立仓库是为了有独立的停用开关：随时可转 private 或删除，不影响 `research-notes` 阅读站。
- 公开入口：<https://zhangnenghui339.github.io/ai-discussions/> · 文件清单 [llms.txt](llms.txt)
- 上游是私有仓库 `personal-ai-context/temp-ai-discussions/`。本仓库是**下游公开副本**，只同步已授权公开的部分，不反向回写。

## 当前议题

| 议题 | 状态 | 入口 | 最后更新 |
| --- | --- | --- | --- |
| 创业经历诊断 | active，收敛阶段 | [founder-diagnosis/README.md](founder-diagnosis/README.md) | 2026-12-17 |

读取顺序：`founder-diagnosis/status.md`（最新进度）→ `founder-diagnosis/README.md`（接手指令）→ `founder-diagnosis/discussions/`（各 AI 日志）→ `founder-diagnosis/conclusions.md`（待确认结论）。

## 给外部 AI 的访问方式

两种地址都可用，内容相同：

- Pages：`https://zhangnenghui339.github.io/ai-discussions/founder-diagnosis/status.md`
- raw：`https://raw.githubusercontent.com/zhangnenghui339/ai-discussions/main/founder-diagnosis/status.md`

`.md` 以 `text/markdown` 原样返回，不做渲染（保留 `.nojekyll`）。浏览器可能直接下载；要在浏览器里读，用首页上每条的「在 GitHub 阅读」链接。

## 公开边界

公开版相对上游做了三处删减，**不要在同步时还原**：

| 项 | 处置 | 原因 |
| --- | --- | --- |
| `context.md`（完整交接底稿） | 发**脱敏派生版** [`context-public.md`](founder-diagnosis/context-public.md)，原件不公开 | 原件含存款、房贷、月度生活开支及由其推算的现金流测算 |
| `2026-12-17-session-handoff.md` | **不公开** | 含本地绝对路径、邮件工具配置与邮箱地址 |
| 存款余额「求职红线」的数值 | 各文件统一改为定性表述 | 散见 `context.md`、`gemini.md`、`claude.md` |
| 服务器本地路径 | 全局替换 | 暴露目录结构，对外无信息价值 |
| 指向私有仓库的链接 | 改为纯文本，不留死链 | 外部 AI 打开必然 404 |

`context-public.md` **保留**：目标与约束的定性描述、能力结构与事实边界、全部 35 轮问答、收敛状态与未决问题池。所需的 9 条脱敏规则是强制的——上游若改写了其中任一段落，同步会直接失败而不是静默发布。

⚠ 仍在公开版中的两类数字，是有意保留的，如需去掉请明说：成熟期月净收入目标（2–3 万元）、微型资产收购的价位带（5–15 万元 / $7k–$21k）。前者是目标不是资产，后者是市场价位带；两者都已散落在多份讨论日志的推理链里。

其余边界：不公开家庭与亲子记录、成绩、账单、凭证、账户资料；第三方个人姓名一律替换；不放置追踪脚本与外部依赖。

## 同步

```bash
python3 scripts/sync_from_private.py   # 预演，只打印将要变更的文件
python3 scripts/sync_from_private.py --go
python3 scripts/build_index.py         # 重建 index.html 与 llms.txt
```

同步脚本会在复制后扫描财务数字、邮箱、绝对路径和私有仓库链接；命中即报错中止，不会把敏感内容带上线。
