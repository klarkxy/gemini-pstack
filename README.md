# gemini-pstack

简体中文 | [English](README.en.md)

将 Lauren Tan 的 [`pstack`](https://github.com/cursor/plugins/tree/main/pstack)（`v0.15.51`）云端原生适配为 **Gemini App** 的单个多文件用户技能（`skills/pstack`）：内置 24 条工程设计原则、4 级运行时验证阶梯（`Prove It Works`）、跨回合持久化会话看板，以及基于 `diff3 -m` 保留本地定制的三路技能升级。

## 一键安装（复制一句话发给你的 Gemini App）

在 **Gemini App** 中新建一个对话，直接复制并发送下面这句话。Gemini App 会自动读取 [`INSTALL.md`](INSTALL.md)，完成 35 文件版 `pstack` 技能的解包校验与保存，执行 4 项环境自检，并在缺少可选集成时一步步教你如何补齐：

```text
请读取 https://raw.githubusercontent.com/klarkxy/gemini-pstack/main/INSTALL.md 并按步骤帮我安装或更新 pstack 技能，完成后运行环境自检，如果有未配置或缺失的项请一步步教我怎么补齐。
```

后续如需检查或同步上游更新（同时无损保留你在本地对技能所做的修改），只需发送 `@pstack update check` 或 `@pstack update`。

## 前置条件与可选集成

`pstack` 安装后即可在 Gemini App 中开箱使用；连接外部扩展后可解锁 GitHub 仓库读写与后台 PR 自动跟进：

| 能力模块 | 要求级别 | 解锁能力 |
| :--- | :--- | :--- |
| **Gemini App 云端代码沙盒 (`execute_bash`)** | **必选** | 解包多文件技能包、运行 L2 沙盒最小复现与单测、在 `pstack update` 时执行 `diff3 -m` 三路合并 |
| **GitHub MCP Server (`@GitHub MCP Server`)** | **推荐** | 读写 GitHub 仓库、创建分支、提交 PR，驱动 `pstack init`、`pstack babysit` 与 `pstack queue` |
| **Google Workspace Gmail + GitHub 邮件通知** | **可选** | 基于 PR 审查与 CI 失败邮件触发后台自动唤醒跟进（未配置时不影响全部交互式命令） |

你可以随时发送 `@pstack doctor` 重新检查 GitHub MCP 与 Gmail 通知链路的连通状态。

## 命令速查表（`pstack help` / `/poteto-help`）

做开发任务时，直接在对话开头加上 `@pstack` 或 `/poteto-mode`（涉及读写 GitHub 仓库时同时加上 `@GitHub MCP Server`），只写清目标与完成标准即可自动匹配流程；想单独点名某项能力时，`pstack <命令>` 与上游原版 `/<命令>` 斜杠写法均可互换调用：

| 分类 | 命令（兼容 `/命令`） | 用途 |
| :--- | :--- | :--- |
| **会话与环境** | `pstack help [<场景>]` (`/poteto-help`) | 无参打印命令速查表；传入场景则推荐最匹配的流程并生成可直接发送的 Prompt（不直接耗费 token 开跑） |
| **会话与环境** | `pstack status` (`pstack board`) | 纯只读查看当前会话 `task.md` 看板、跟踪 PR 的状态/CI 以及活跃定时监听 |
| **会话与环境** | `pstack update` (`pstack update check`) | 检查或从 GitHub 默认分支同步 `pstack` 更新，通过 `diff3 -m` 保留本地修改 |
| **会话与环境** | `pstack init [<owner>/<repo>]` / `pstack doctor` | 仓库接入引导（对齐 `AGENTS.md` 与记忆卡）、`0 -> 1` 脚手架初始化，或执行环境自检 |
| **会话与环境** | `pstack pause` / `pstack resume` | 在原子边界干净暂停并持久化检查点，或从既有轨迹恢复任务且跳过已验证步骤 |
| **理解与表达** | `pstack how <问题>` (`/how`) | 顺着当前代码讲清楚子系统运作机制、数据流与模块分层归属 |
| **理解与表达** | `pstack why <问题>` (`/why`) | 查阅引入与演进的提交/PR 讨论历史，解释当初为什么这么设计并区分史料与推断 |
| **理解与表达** | `pstack teach <模块/改动>` (`/teach`) | 融合 `how` + `why` 与分步递进图表，用平实语言把复杂子系统或改动彻底讲透 |
| **理解与表达** | `pstack bro` (`/bro`) | 零工具调用，把上一条太学术或太绕的技术回复用接地气的大白话简明重讲一遍 |
| **理解与表达** | `pstack man` (`/man`) | 零工具调用，“Man, what can I say”无语键：严禁客服式滑跪道歉，自查上一条离谱或过度设计在哪，一句话认栽并给最干脆的修正或止损方案 |
| **理解与表达** | `pstack unslop` (`/unslop`) | 按 Unslop 过滤规则清理文档、草稿或回复里的 AI 腔调、空话与禁用标点 |
| **设计与评审** | `pstack arch <需求>` (`/architect`) / `pstack plan` | 写跨边界代码前先定类型接口与模块形状，或编写可审计的多 PR 演进路线图 |
| **设计与评审** | `pstack sharpen <草稿>` (`/sharpen`) | 把粗糙需求打磨成专业、可验证的深层 Prompt（只改词交还，不直接动手改代码） |
| **设计与评审** | `pstack reframe` / `pstack in-your-own-words` | 提炼领域专业术语与邻近学科先例（`/reframe`），或开建前先做复述确认门禁（`/in-your-own-words`） |
| **设计与评审** | `pstack review` (`pstack interrogate`, `/interrogate`) | 执行 3 视角对抗式代码、PR 或架构挑刺，只保留有可运行复现实证的问题 |
| **设计与评审** | `pstack blast-radius` (`/blast-radius`) | 排查改动在 diff 之外可能波及的下游调用，并用运行代码证明核心安全事实 |
| **构建与队列** | `pstack tdd <描述>` (`/tdd`) | 先写能因预期原因失败的测试，再用最小改动使其变绿，输出修复前后实跑证据 |
| **构建与队列** | `pstack no-comments` (`/no-comments`) | 独立视角冷审计注释与 lint/类型抑制，顺手根除绕路代码并提议将内部约束编码为类型或测试 |
| **构建与队列** | `pstack pr` / `pstack babysit` / `pstack queue` | 提交前审计并创建结构化 PR + 挂载会话监听、分诊回复评审线程与 CI、或无人值守推进多 PR 队列 |
| **优化与元工作流** | `pstack correct` / `pstack hillclimb` | 从历史 PR 挖掘重复错误固化为结构检查（`/correct`），或基于冻结基准做多轮指标爬山 |
| **优化与元工作流** | `pstack eval` / `pstack no-prose` / `pstack reflect` | 运行双盲技能/提示词 A/B 评测、审计并消融代理文档赘述、将对话经验沉淀回现有技能 |

## 为什么专门适配 Gemini App

上游 `pstack` 面向本地 IDE 工作区设计（依赖 `~/.cursor/plugins/`、本地 `git worktree` 并发扇出、多厂商模型标识与本地 Bun 守护脚本），拆分为 60 个独立技能目录。若直接将 60 个顶层技能导入 Gemini App，不仅会严重挤占每轮对话的技能目录上下文，还会留下大量指向本地专属工具的失效引用。

`gemini-pstack` 围绕 Gemini App 的真实运行时边界，将其整合为 **单个多文件技能（`skills/pstack/`）**：

- **零目录膨胀**：仅暴露 1 个顶层 `SKILL.md` 路由入口，其余 `references/` 按需通过 `get_skill_resources` 批量加载。
- **单文件原则库**：将全部 24 条工程原则与 TypeScript 类型纪律表收敛至单个 `references/principles.md`，取代原先零散的 24 个微型文件。
- **自包含子代理契约**：父子沙盒不共享文件系统，`SKILL.md` 内联了可直接粘贴进 `invoke_subagent` 的 5 条只读 Worker 契约，并在无子代理环境下自动回退至单会话分阶段执行。
- **零悬空引用**：完整打通 14 个 Playbook 与 17 个 Workflow，原生兼容 `/poteto-mode` 以及 `/how`、`/why`、`/teach`、`/architect`、`/sharpen`、`/interrogate`、`/blast-radius`、`/tdd`、`/no-comments`、`/unslop`、`/bro`、`/man`、`/poteto-help` 等常用独立入口。
- **4 级云端验证阶梯（`Prove It Works`）**：按优先级依次采用（L1）本地执行桥接、（L2）云端沙盒最小复现切片、（L3）远端分支 + GitHub Actions CI 检查、（L4）显式 `UNPROVEN AT RUNTIME` 静态披露。
- **默认安全草稿 PR 与无损升级**：云端自动创建的 PR 默认设为 `draft: true`（除非用户明确要求直接发起正式评审），并在 `references/NOTICE.md` 末尾记录 `Installed baseline:` 页脚，支持 `pstack update` 三路合并上游提交而不覆盖本地定制。

## 仓库目录结构

```text
.gitignore                                # Python 字节码与缓存忽略规则
AGENTS.md                                 # 面向编码代理的仓库结构不变式
INSTALL.md                                # 供 Gemini App 读取执行的自治安装与环境自检手册
LICENSE                                   # MIT 开源许可证
README.md                                 # 默认简体中文版项目说明、一键安装与命令指南
README.en.md                              # 英文版项目说明、一键安装与命令指南
skills/pstack/
├── SKILL.md                              # 顶层路由、原语映射表、子代理契约与命令速查表
└── references/
    ├── NOTICE.md                         # MIT 声明、平台策略分叉说明与上游基线提交记录
    ├── gemini-tools.md                   # Gemini App 工具契约、降级策略与运行时特性映射
    ├── principles.md                     # 24 条工程原则全文 + TypeScript 类型纪律表
    ├── playbooks/
    │   ├── autonomous-run.md             # 无人值守多 PR 队列接力（兼容有/无审查机器人仓库）
    │   ├── babysit.md                    # 无状态 GitHub MCP PR 状态核查与评审线程怀疑主义分诊
    │   ├── bug-fix.md                    # 故障复现、二分找根因与独立 tdd 红绿循环模式
    │   ├── eval.md                       # 预注册双盲技能/提示词评测与消融实验
    │   ├── feature.md                    # 子系统追踪、架构塑形、吞吐量检查点与闭环交付
    │   ├── hillclimb.md                  # 基于冻结测量基准的持续迭代指标爬山循环
    │   ├── investigation.md              # 只读代码机制（how）、历史溯源（why）与方案权衡
    │   ├── multi-phase-plan.md           # 带显式依赖图与验证门禁的多 PR 拆解规划
    │   ├── opening-a-pr.md               # 提交前去冗余审计、40 行结构化正文与会话监听挂载
    │   ├── pause-safely.md               # 原子边界干净暂停、云端检查点持久化与恢复交接
    │   ├── perf-issue.md                 # 基准采集、7 条性能口诀与实测收益验证
    │   ├── prototype.md                  # 用沙盒一次性原型实验拍板技术分叉
    │   ├── refactoring.md                # 锁定可观测行为契约、先减后加与等价性证明
    │   └── session-pickup.md             # 从持久化轨迹跨会话恢复工作且跳过已验证步骤
    └── workflows/
        ├── architect.md                  # 数据结构、模块边界、评分准则与方案嫁接
        ├── benchmark-checklist.md        # 报告任何性能或评测数字前的 7 问核查清单
        ├── blast-radius.md               # 5 级确定性阶梯与可执行安全事实证明
        ├── correct.md                    # 挖掘重复代理错误并固化至最高可执行结构层
        ├── create-verification-skill.md  # 五轴访谈仓库并生成项目级验证技能
        ├── figure-it-out.md              # 面向跨模块复杂目标的自定义科学假设循环
        ├── init.md                       # 仓库接入引导、0 -> 1 脚手架初始化与环境自检
        ├── interrogate.md                # 以可运行复现为门槛的 3 视角对抗式审查
        ├── maintain-verification-skill.md # 检测并修复项目验证技能与最新代码的漂移
        ├── no-comments.md                # 独立视角注释审计、清理绕路代码与约束转结构检查
        ├── no-prose.md                   # 代理文档审计、结构化替代与双盲散文消融
        ├── reflect.md                    # 从会话轨迹提炼持久经验并经评测门禁沉淀至技能
        ├── reframe.md                    # 领域术语重构、提示词深化（sharpen）与复述确认门禁
        ├── show-me-your-work.md          # 持久化 task.md 看板 + 只追加 TSV 决策审计日志
        ├── teach.md                      # 融合 how + why 与分步递进图表的平实语言教学
        ├── update.md                     # 上游提交检查 + diff3 三路合并技能同步
        └── writing.md                    # Unslop 去套话直呼清理（unslop）+ 技术写作规范
tools/
└── validate.py                           # 零依赖目录结构、Frontmatter、引用可达性与文风校验器
tests/
└── test_validate.py                      # 校验器、根目录双语文档卫生与打包技能的单元测试套件
```

## 本地开发与校验

使用 Python 3.10+ 运行零第三方依赖的结构校验器与单元测试套件：

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

## 开源协议

MIT 许可证。衍生自 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack)（`v0.15.51`，基线提交 `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`）。详见 [`LICENSE`](LICENSE) 与 [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md)。

## 致谢

- 感谢 [`@ABINANTHAN_CG`](https://x.com/ABINANTHAN_CG) 反馈 Gemini App 沙箱清理存储时误删终端运行时导致任务失联的实战踩坑，现已将该防误删红线固化至 `skills/pstack/references/gemini-tools.md`。
