# Codex 通用工程开发规范与验证体系

**状态：已形成 Draft 候选。** 本机接续和两轮方案关卡运行证据见下，最终 CI 查 PR 当前 head。 交付目标是在专用分支形成可单独复用的 1.0 候选包，在明镜以真实任务验证，并通过 Draft PR 交给用户决定是否合并。

## 2026-12-23 · 渐进式项目规则整理优化与通用规范包 1.1 升级（已实施并完成本机验证）

基线：`main`（`c844dfd`），任务分支 `codex/project-rules-optimization`。依据对 Anthropic（上下文预算与按需 Skills/Hooks）、OpenAI（Harness Engineering 短入口地图与确定性门禁）、ETH Zurich（Gloaguen et al. `AGENTS.md` 实证评测）、HumanLayer、Thoughtworks（Progressive Context Disclosure）、Stripe（Minions 局部规则与确定性编排）及 Vercel（Agent Skills）的权威实践调研，整理优化明镜项目规则并同步升级可独立复用的通用规范包。

### 四条实现边界

- **必需行为：**
  1. 将根 [AGENTS.md](../../AGENTS.md) 收敛为高信噪比常驻入口（目标 ≤ 100 行，机械门禁上限 `MAX_ROOT_AGENTS_LINES = 120` 行），完整纳入 [原工程规则](../archive/engineering-v1/AGENTS.md) 中仍有效的全部安全、业务共享、阶段另批、编码与停止条件（按 R3 [D01–D13](../requirements/current-engineering-requirements.md) 与 [DeerFlow 架构基线](../designs/current-architecture-baseline.md) 校准），并保留明镜项目层工程纪律（分平台 wheel 哈希锁、独立 checkout 与 Compose 资源归属、GitHub ARM64 `P1 acceptance` 合并门禁、同 PR 文档同步与旧分支同步 `main`、复用既有任务总账、实质取舍送审绑定明镜条款），彻底解除根规则对 `docs/archive/` 归档文件的前置必读依赖。
  2. 保持 [engineering-standard/](../../engineering-standard/README.md) 100% 独立可移植（零明镜业务/工具路径耦合、零 `../` 越界链接，升级为 `1.1.0-rc.1`，完整保留 `engineering-standard/templates/review.md` 原路径及核心回执要求以兼容 `start_implementation.py`），新增跨项目通用按需技能 `independent-review`（严格区分原生子代理 `solution_reviewer` 与备用 CLI 关卡 `solution-reviewer` 两套枚举）与 `tech-selection-and-triage`（每个 `SKILL.md` 目标 ≤ 90 行，机械门禁上限 `MAX_SKILL_LINES = 120` 行），连同既有 `engineering-handoff` 一并软链接入 `.agents/skills/`。
  3. 对 [docs/engineering-standard.md](../engineering-standard.md)（升级版本号至 `1.1.0-rc.1` 并保留明镜项目级复用与排障评审条款正文）、[docs/development.md](../development.md)、[docs/PLANS.md](../PLANS.md)、[docs/index.md](../index.md)、[docs/repository-layout.md](../repository-layout.md)、[docs/archive/README.md](../archive/README.md)（保留指向 `engineering-v1/AGENTS.md` 的历史追溯链接以防断链脱管）与 [README.md](../../README.md) 去重并统一语义，消除“根规则仍加载归档 v1 规则”的过时表述。
  4. 扩展 [scripts/check_development_docs.py](../../scripts/check_development_docs.py) 及 [单测](../../scripts/tests/test_development_docs.py)：
     - `check_package(package)`：保持无 `skills/` 临时目录完全兼容既有单测；当 `(package / "skills").exists()` 时，忽略 `.DS_Store`，校验其下每个条目均为包含精确大小写 `"SKILL.md"`（兼容 macOS APFS 与 Linux ext4）的目录，校验每个 `SKILL.md` 行数 `<= 120` 及纯标准库单行 YAML frontmatter（首行 `---`、闭合 `---`、非空正文、剥离匹配首尾引号后非空且非块标量符 `>`/`|` 的 `name` 与 `description`、`name == skill_dir.name` 且匹配 `^[a-z0-9-]+$`）。
     - `check_skill_entry(root, package)`：不解析 frontmatter（保持 0 字节 `canonical.touch()` 旧单测原样通过），动态枚举 `package / "skills"`（为空时回退校验 `STANDARD_SKILL`）与 `root / ".agents/skills"` 下非 `.DS_Store` 条目（用 `is_symlink() or exists()` 捕获悬空软链），校验集合严格一一对应、精确大小写 `"SKILL.md"` 且 `resolve()` 到规范包对应文件。
     - `check_root_agents(root)`（仅在仓库模式调用，不混入 `--package`）：校验根 `AGENTS.md` 行数 `<= 120`，且既无归一化后落入 `(root / "docs/archive").resolve()` 的 Markdown 链接，也无代码块内外的 `docs/archive` 路径文本依赖。
- **兼容边界：** 保留 `scripts/check_development_docs.py` 的全部既有 CLI 参数（`--status`、`--task`、`--package`）、导出符号（`ENTRY_POINTS`、`STANDARD_SKILL`、`PROJECT_SKILL`、`check_package`、`check_skill_entry`）及全部 5 项既有单测不改弱断言；保留 `engineering-standard/templates/review.md` 与 `start_implementation.py` 兼容；保留 `.codex/agents/solution-reviewer.toml` 与规范包角色逐字节一致；保留跨文档活跃标题/HTML 锚点并新增单测守护（`README.md#当前项目状态`、`docs/engineering-standard.md#最终效果优先与成熟工程能力复用原则`、`#问题解决优先与上游修复复用`、`docs/development.md#现有环境怎么使用`、`#采用依据与核验版本`、`docs/designs/current-architecture-baseline.md#stage-gate-crosswalk`、`#capability-onboarding`、`docs/requirements/current-engineering-requirements.md#知识库岗位需求如何沿用`）；归档文件 `docs/archive/engineering-v1/AGENTS.md` 原文只读保留并由 `docs/archive/README.md` 持续链接受检。
- **不支持 / 本轮范围外：** 不修改历史运行时（`docs/archive/legacy-runtime/`）、不改动 `.github/workflows/verify.yml` 或服务器合并保护规则、不引入第三方 Python 依赖、不改写业务需求（D01–D13）或阶段批准状态，未经用户明确要求不执行 `git push` 或自动合并。
- **可复用既有路径：** 复用既有 `Makefile`（`make check`）、`scripts/check_development_docs.py`、`.codex/agents/solution-reviewer.toml` 原生独立评审机制及本任务记录总账（不另建重复任务总账）。

### 候选方案 v2 与 v1 有效红线完整承接映射

| 原 v1 规则章节 | 现行完整保留与校准方式（按 R3 D01–D13 与 ADR 0003 逐条核对） | 承接位置 |
| --- | --- | --- |
| 不可违反的原则 | 不按首期业务、岗位或 Agent 数量固定整体结构，不为每项逻辑职责拆微服务或并行双顶层持久化调度器；普通确定性程序直调获准业务接口（零模型调用），动态分析/工作流/异步/调度优先复用 DeerFlow 原生能力，**异构入口必须共享同一底层业务能力与资源权限，同一正式效果不得有多个冲突权威，普通业务模块不耦合宿主内部细节**；能力注册/接入、发布、授权分离（可发现不等于获准调用）；**模型输出的工具调用、历史人工审批记录或旧权限快照均不构成当前执行授权**；运行/线程状态与正式业务事实、写入收据、真实费用权威分离（按需关联业务与运行 ID，不强制全局单一总账）；运行/编排可能至少执行一次，正式业务副作用的幂等与结果确认由可信业务/资源边界保障；优先复用经核验的成熟组件公开接口与原生机制，不擅自重写底座或长期维护未获批 fork；调研报告或历史归档中的示例代码不视为已通过安全审查或可直接用于生产；剔除旧 Temporal/LangGraph 专属绑定 | 根 `AGENTS.md`（核心红线）+ `tech-selection-and-triage` Skill |
| 阶段门禁 | 按 `H → W0a/W0b → G（含独立盲接 AC-17）→ M → T/P` 执行（对应原 P0–P3 真实目标）；**W0、G、首个正式业务 M、T/P 即使前置技术检查通过也必须另获项目方明确批准方可进入，G 全部必要公共能力（含 AC-17）不得延后到 M**；任何阶段失败或缺证据先交证据与方案，不绕过门禁，CI 绿灯不等于阶段、业务或生产批准 | 根 `AGENTS.md` + `docs/designs/current-architecture-baseline.md` |
| 安全要求 | **所有受限资源读取（含跨人/跨岗隔离）、敏感与正式写操作、资料用途（purpose）及对外发送（outbound）在实际 I/O 前由可信资源端实时核验身份、角色、资源与动作权限**；**严禁将宿主全局 admin/user、内部共享 token、默认 owner 或模型参数充当业务主体**；**任何缺失、失效（过期/撤权/停用）或不可达的关键授权、发布、资金硬限门禁一律默认拒绝（fail-closed）**；对不支持幂等或结果查询的外部正式副作用，超时结果未知时禁止盲目重试，**未知结果不得假报成功或失败**；取消只停止后续驱动，**取消后的迟到结果仅更新真实状态而不驱动下游或伪造完成，不把取消描述为外部已发生副作用自动撤销，也不把自动补偿当成普遍可逆能力**；权限变更与普通资料撤回停止新访问与新检索（合法历史原则保留但不得充当新有效事实或跨人越权依据，紧急禁用与特殊许可按要求严控）；**重要业务事实、审计与收据必须可靠持久化，不能仅依赖可采样遥测或模型/Trace 自述**；明确资金硬限可靠控制；开发测试默认仅用合成数据与隔离服务（另批关口如 W0/G 测试身份与中立资源、M 获准资源按该关口明确授权执行，严禁未授权真实敏感/内部数据），密钥与凭据绝不进入代码、日志、Git 历史或模型上下文 | 根 `AGENTS.md`（硬边界） |
| 编码规则 | 使用类型标注、结构化错误、清晰版本化/兼容契约与可重复测试；第三方组件通过公开接口/适配器集成，不侵入上游核心；新增依赖、Action 与容器镜像固定版本/摘要并核验架构兼容（分平台哈希锁，不照搬 ARM64 wheel 到 x86_64）与许可证，禁止未经审核的浮动生产镜像；按需关联任务、运行、操作与产物标识；无真实测量不得宣称性能指标、代码行数、人天、零超支或生产可靠性；在独立任务分支与专属 checkout/Compose 资源下工作（禁全局 `docker prune` 或清理他任务资源），按逻辑单元仅暂存本任务文件并说明新增/变更原因、实际验证、未验证事项与回滚路径 | 根 `AGENTS.md` + `engineering-standard/quality.md` |
| 何时停止并报告 | 许可证、安全制品或可取得性存在阻断；**原生机制与合理局部适配仍无法满足必需的业务恢复时效/可靠性或基本安全隔离**；正式业务写入发生重复副作用、无法确认结果或出现冲突权威；撤权/停用后仍可新访问受限资源或执行敏感操作；**子任务/子代理委派或重试绕过资金硬限/配额、工具授权范围（tool scope）、外发边界或取消约束**；接入新能力须大规模重写底座核心或另建重复平台；缺少关键取舍输入，或即将触及未获授权的生产环境、外部付费服务、真实敏感数据、远端推送与合并发布 | 根 `AGENTS.md`（停止并报告） |

实施后必做实测（响应 F5）：（1）将 `engineering-standard/` 独立复制到仓库外临时目录运行 `--package` 正反例检查；（2）运行完整 `make check`（含全部既有单测与新增的技能集合、frontmatter、根规则预算/禁归档引用、活跃锚点守护单测）及 `--status --task`；（3）通过独立只读子代理实测从新根 `AGENTS.md` + `.agents/skills/*` 冷恢复与三技能发现，如实登记已验证表面与宿主未安装 `codex` CLI 的实际边界。回退路径：在独立分支 `codex/project-rules-optimization` 撤销本轮提交（或丢弃该未合并分支），既有 `main` 的入口与测试不受影响。

#### 独立方案初审（`MJ-RULES-20261223-R1`）及原设计者处置

独立无历史子代理会话 `4ec7335c-f480-4f15-8c31-28da43d06dfb`（角色 `solution_reviewer`）核对了全部 9 份核心文件及关联规范/单测，返回原文回执与结论 `REVISE`（1 项 `blocking`、3 项 `required`、1 项 `experiment`、1 项 `optional`）。原设计者已逐项核实并在候选方案 v2 全部采纳修订，送交新独立会话复审后再启动实施：

| 发现编号与级别 | 评审指出的问题 | 原设计者处置（已写入候选方案 v2） |
| --- | --- | --- |
| F1 `blocking` | v1 承接映射收窄了受限读取/用途/外发核权与防主体伪造、漏掉历史审批记录与门禁“失效”态、漏掉可信边界幂等/未知禁假报/取消迟到结果禁推下游/审计不靠采样遥测、漏掉异构入口共享同一业务模块与宿主解耦、漏掉跨阶段另获批准与 G 禁延后至 M、漏掉恢复隔离不足与子任务绕过 scope/外发/取消两条停止条件 | 在承接映射表与新根 `AGENTS.md` 完整补齐全部 6 项经 R3/DeerFlow 校准后的红线，确保解除归档 v1 前置必读后零有效约束丢失 |
| F2 `required` | 通用规范包须零明镜耦合且不可删改 `templates/review.md`（`start_implementation.py` 依赖）及不可混淆原生/CLI 两套枚举；根 `AGENTS.md` 须保留明镜专属送审条款传递与分平台锁/Compose 隔离/ARM64 门禁等纪律 | 明确 `engineering-standard/skills/*` 仅含跨项目通用规程、原样保留 `templates/review.md`、区分两套角色枚举；根 `AGENTS.md` 显式保留明镜复用与排障条款送审绑定及全部项目执行纪律 |
| F3 `required` | `check_development_docs.py` 新增门禁若改变无 `skills/` 或 0 字节 `SKILL.md` 行为会破坏两项既有单测；需明确 `SKILL.md` 行数上限，并处理无第三方库的 YAML 空引号/块标量、macOS `.DS_Store`/悬空软链/APFS 大小写及根 `AGENTS.md` 禁 `docs/archive` 归一化与文本绕过 | 明确 `MAX_SKILL_LINES = 120`；按 `check_package`（仅在 `skills/` 存在时校验精确大小写 `SKILL.md`、行数与单行引号安全 frontmatter）、`check_skill_entry`（一对一软链与悬空检测，不重复查 frontmatter）、`check_root_agents`（仓库模式查 ≤120 行及链接/文本禁引 `docs/archive`）拆分职责并补齐正反例单测 |
| F4 `required` | 兼容边界漏列 `README.md#当前项目状态` 等活跃锚点；`docs/engineering-standard.md` 需同步版本至 `1.1.0-rc.1` 并保留明镜评审正文；`docs/archive/README.md` 需保留 `engineering-v1/AGENTS.md` 链接防脱管 | 全部纳入兼容边界与实施清单，保持 `docs/archive/README.md` 对 `engineering-v1/AGENTS.md` 的历史追溯链接 |
| F5 `experiment` | 需实测仓库外临时目录 `--package` 独立校验、全量 `make check` 及新会话/子代理对三技能与新根规则的发现与恢复 | 列入实施阶段必跑验证清单，在任务记录如实登记本机实测输出与未安装 `codex` CLI 的边界 |
| F6 `optional` | 微调 `docs/PLANS.md` L36 措辞，并在 `test_development_docs.py` 增加受保护活跃锚点守护单测 | 一并采纳，新增 8 个跨文档活跃锚点的回归单测 |

#### 独立方案复审（`MJ-RULES-20261223-R2`）、独立代码审查（`MJ-RULES-CODE-20261223-CR1`）与本机实测收据

1. **独立方案复审放行（`MJ-RULES-20261223-R2`）：** 新建无历史独立子代理会话 `815673e5-2a2a-45cc-b44f-67a723d8cbce`（角色 `solution_reviewer`）复核候选方案 v2 与全部 10 份权威材料，确认 F1–F6 全部闭环，返回 `PASS`（0 `blocking`、0 `required`），其提出的 Python 3.9+ 纯标准库兼容、ATX/HTML 双锚点解析与根规则操作细则核对三项 `optional` 加固一并在实施中采纳。
2. **提交前独立代码审查与冷恢复实测（`MJ-RULES-CODE-20261223-CR1`）：** 新建无历史独立只读子代理会话 `028a42d4-ed3e-469f-a213-4b46eb8e292e`（角色 `code_reviewer`）审查全部 24 份新增/修改文件并仅从根 `AGENTS.md` 执行冷恢复与技能发现测试：
   - **冷恢复与三技能自动发现收据：** 新会话启动时宿主运行环境已在 `<skills>` 清单中自动发现并挂载 `.agents/skills/{engineering-handoff,independent-review,tech-selection-and-triage}/SKILL.md` 全部三项仓库技能；仅从 41 行根 `AGENTS.md` 即定位本记录、识别 `python3 scripts/check_development_docs.py --status --task docs/tasks/engineering-standard.md` 首个只读动作并完整获知校准后的项目红线，无需读取 `docs/archive/`。
   - **审查发现与闭环修复：** 审查返回 0 `P0`、1 `P1`、2 `P2`、2 `optional`，原实施者已全部修复并补充回归单测：
     - `F1 (P1)`：`skills/{independent-review,tech-selection-and-triage}/SKILL.md` 中 `../../` 跨出 `skills/` 的相对链接在复制安装模式或从 `.agents/skills/` 词法解析时会落入不存在的 `.agents/{agents,adapters,templates}/`。已改为无歧义路径说明（仅保留 `skills/` 内部的同级技能相对链接），并在 `check_package_skills` 新增机械门禁与单测：禁止 `SKILL.md` 本地链接跳出 `skills/` 目录。
     - `F2 (P2)`：`docs/index.md` L25 残留“仍被加载的工程规则”旧表述。已修正为“已校准合入根规则的历史工程原件”。
     - `F3 (P2)`：同步更新本任务记录的实施完成状态、评审回执与实测收据。
     - `Optional 1 & 2`：同步补齐 `docs/development.md` 的 `make check` 表格验证范围说明；在 `check_root_agents` 增加拒绝根 `AGENTS.md` 为符号链接的防绕过检查及单测。
   - **代码复审收据（`MJ-RULES-CODE-20261223-CR2`）：** 新建无历史独立只读子代理会话 `42968a1f-c876-43ec-8262-83506acf5ee3` 对修复后候选逐行复审，确认 CR1 全部问题闭环且宿主 `<RULE>` 与 `<skills>` 已自动加载 41 行新根 `AGENTS.md` 及全部 3 项技能，返回 `SCOPED_CLEAN`（`P0/P1/P2/optional` 均为 0）。
3. **本机命令与环境边界实测结果：**
   - **根与技能预算：** 根 `AGENTS.md` 为 41 行（≤ 100 行目标与 120 行机械上限）；`engineering-handoff`、`independent-review`、`tech-selection-and-triage` 三份 `SKILL.md` 分别为 13、31、33 行（≤ 120 行机械上限）。
   - **全量检查与多 Python 兼容：** `make check` 通过（42 个 Python 文件语法、19 项架构边界单测、29 项脚本单测、38 份项目文档与 16 份规范包文档校验退出 0）；系统 `/usr/bin/python3`（`Python 3.9.6`）运行 `--package` 与仓库全量检查均退出 0。
   - **独立导出与零耦合核验：** 将 `engineering-standard/` 复制到仓库外 `mktemp -d` 临时目录执行 `--package` 通过，注入越界链接负例返回非零；全包 grep 确认零明镜业务/架构专有术语耦合。
   - **外部/客户端边界说明：** 本机 `/Users/mac/.local/bin/codex` 包装脚本返回未安装 `@openai/codex` CLI，因此本轮独立方案评审与独立代码审查均通过当前宿主原生无历史只读子代理完成；同时已按用户确认同步优化本机双端全局规则（备份原件并统一任务分支 PR 自动交付闭环、禁止直推 `main`/强推/自动合并），恢复根 `AGENTS.md` 的 R3 任务分支自动推送与 PR 交付口径并推送远端验证 GitHub 原生 ARM64 `P1 acceptance`。

## 2026-11-25 · 明镜项目的成熟工程能力复用原则

[PR #25](https://github.com/zhuquanwei111/mingjing---agent/pull/25) 在项目层补充[选型与审查规则](../engineering-standard.md#最终效果优先与成熟工程能力复用原则)。基线为 `e759892`。后续独立回执、最终候选和合并门禁结果随同一 PR 保存，维护者决定合并。

首稿 `9d6fcd2` 修改了项目 reviewer 的一份副本，角色一致性测试在三个作业中均失败。[独立初审 MJ25-R1](https://github.com/zhuquanwei111/mingjing---agent/pull/25#pullrequestreview-6054012298) 还指出模板里的规范链接进入 PR 正文后失效。修订恢复共用角色，通过根规则及送审材料传递明镜条款；模板改用正文可打开的仓库链接，并区分日常维护和已审方案的实施。通用包、测试与验收入口沿用既有版本。

## 任务边界和接续

[受控需求 1.0](../requirements/engineering-standard.md)记录原始任务和追加验收，供评审按 Git 版本读取。

- **已授权：** 本地调查、文件修改、针对性验证、独立审查、任务分支提交、推送、Draft PR 及本轮 CI 验证。在同一任务中收取审查结果、修复和复验。人工合并由用户决定。
- **交付边界：** 使用现有订阅和公有仓库的标准 GitHub 执行器。生产发布、敏感数据、全局配置变更、新增费用及第三方共享在本任务授权之外。跨项目适用性由后续真实项目验证。
- **真实基线：** 2026-11-23 读取 `main` 为 `fdf04240eba747a9a681a1dad627da22d4b89cdd`。[PR #2](https://github.com/zhuquanwei111/mingjing---agent/pull/2) 由用户合并。唯一开放的 [Draft PR #3](https://github.com/zhuquanwei111/mingjing---agent/pull/3) 的 head 为 `7ddb93e6d50072a81da8df221702d74f27cc207a`。
- **代码状态：** 从上述 #3 提交建立 `codex/engineering-standard` 的独立 Git 工作区。原 `main` 工作区含用户未跟踪的 `mingjing-codex-engineering-v1/mermaid-diagram.png`。本任务独占该分支中新增的进度记录和后续规范文件，实际状态以 Git 回读为准。
- **恢复入口：** 读 [AGENTS.md](../../AGENTS.md) 和[长任务约定](../PLANS.md)，运行 `python3 scripts/check_development_docs.py --status --task docs/tasks/engineering-standard.md`，对照当前分支、HEAD、工作区与 PR。命令只读本地，远端状态另行核实。
- **本次只读冷恢复的首个安全动作：** 从仓库根运行 `python3 scripts/check_development_docs.py --status --task docs/tasks/engineering-standard.md`。完成后报告实际工作区、HEAD、任务范围、已有验证和剩余动作。实施阶段继续按授权实现方案评审入口和故障拦截，之后独立审查并交付 Draft PR。

## 当前技术事实

根 [Makefile](../../Makefile) 在 #3 候选中统一运行 Python/Shell 语法、源码空白、静态架构导入、脚本单测和开发文档导航。P1 与 P2 使用 Python、pytest、固定分平台 wheel 哈希锁和隔离 Docker Compose。P1 包含 Temporal、PostgreSQL 及不同能力接入路径，P2 的 `core/` 为该提交的公共层，含契约、服务、存储、Temporal/LangGraph 适配与数据库迁移。具体边界和阶段由[项目规范](../archive/engineering-v1/AGENTS.md)与[历史 P2 入口](../archive/legacy-runtime/core/README.md)说明。

[生效规则集](https://github.com/zhuquanwei111/mingjing---agent/rules/27699996) 保护默认分支，要求 PR、解决评审线程，并严格要求 GitHub Actions 的 `P1 acceptance`。服务器规则的必需批准人数为 0，独立审查由项目流程落实。当前 `main` 的同名 ARM64 job 跑 P1，#3 候选在同一 job 加入 P2；amd64 jobs 是辅助回归。#3 的[对应 ARM64 日志](https://github.com/zhuquanwei111/mingjing---agent/actions/runs/44691533084/job/136138243374)属于 #3 head。

[项目配置](../../.codex/config.toml) 保留 `workspace-write` 和 `on-request`。Mac 为 Apple M4、16 GiB，Codex CLI 0.167.0 已使用 ChatGPT 登录；原项目具备项目信任。Mac CLI 的 App Server 只读 `config/read` 分别核对原工作区与本任务 worktree，均加载用户、项目和系统层，解析 `workspace-write`、`on-request`。当前桌面会话声明权限配置为 disabled，执行按该会话的有效边界。Instabox `mj-agent` 服务端显示已暂停，保留其 x64 历史验证；本轮项目改动由 Mac 和现有 GitHub 执行器验证。Daytona CLI 版本 v0.190.0，实例能力尚无本轮证据。

## 拟议方案与可观察验收

1. **跟随 #3 的独立 Draft PR。** 专用分支以 #3 的已核验提交为基线，并暂指向 #3 的分支，使本次差异只含新任务。复用 #3 的检查与恢复能力。备选是以 `main` 为基线，代价是重建或同步开发入口、重复验证，并与 #3 形成交叠。交付前核对两条分支和 PR；依赖有变化时重新评估测试和目标分支。
2. **一个可搬运的版本目录，加一个项目接入。** `engineering-standard/` 持有通用规约、可编辑 Mermaid 图、模板、来源与成熟度说明、一套 Python/Make/GitHub 技术适配和范围明确的技能。仓库根只补入口，明镜的技术、阶段、环境与实测在 `docs/` 项目页。候选版本由 Git 提交、目录版本和变更记录定位，复用时可窄范围复制包并固定来源提交。
3. **复用检查与回流。** 复用现有文档链接、工作区状态和 GitHub 检查入口。扩展包文件的链接覆盖，并检查可发现的技能入口。针对坏链接、越界路径或错配入口运行反例。普通小改动保持轻量，独立方案评审用于实质取舍，独立代码审查用于候选变更。两者均由原 Agent 收取结果。
4. **实测后交付。** 在 Mac 用一个新会话从根规则与本文件恢复任务，实际执行下一条安全验证命令。按装载结果核验本机 Codex 项目设置及技能发现，保留桌面会话的实际差异。检查当前 Space 文档及可用只读能力，再确定 Git 与 Space 的权威边界。提交候选、独立审查、处理反馈后创建 Draft PR，确认对应 GitHub ARM64 run 和完整日志。

## 范围跟踪

C01–C09 沿用[配置总账](codex-development-configuration.md)的编号与定义。补充项同样纳入本轮交付。各项最终记录已纳入的规范和实测边界。

| 项 | 本轮完成信号 | 当前证据 |
| --- | --- | --- |
| C01 需求理解与完成标准 | 需求、范围、兼容和验收可逐项追踪，小改动有轻量路径 | 本记录已开始 |
| C02 项目知识与代码定位 | 真实入口与历史证据可区分，检查覆盖新增引导路径 | 本地与远端基线已核对 |
| C03 任务计划、上下文与接续（R1） | Mac 新上下文从 Git 恢复，执行安全动作并给出结束信号 | #3 有 Linux 历史证据，本轮Mac 新只读会话已成功恢复并执行状态验证，见下 |
| C04 代码质量与架构约束 | 代码和架构规范明确，既有边界检查和反例持续通过 | #3 既有检查，本轮待测 |
| C05 测试与合并门禁 | 分层测试、当前候选、合并规则与 ARM64 日志有对应证据 | 核对 #3 和 live ruleset；本轮结论见 Draft 当前 head 的 CI |
| C06 独立审查、提交和 PR（R2–R4） | 实施者处置独立意见，自动提交和 Draft PR，用户决定合并 | 保留 PR #2 与用户确认，本轮待运行 |
| C07 并行工作与运行环境 | 工作区与运行资源有归属，按当前能力分工和恢复 | 独立工作区已建立，云机待按需使用 |
| C08 可复用流程与技能 | 独立包、模板与工具实际可发现，复用现有执行入口 | 包、Mac 技能发现及真实接续已验证 |
| C09 个人默认、项目配置与权限边界 | 确认本机个人、项目及会话层的实际差异 | Mac CLI 解析实际项目层；桌面原生工具权限实测，Work 未验证 |
| C10 独立方案可行性评审 | 验证实际投递、角色/只读、输入版本、分类意见、实施者处置和失败拦截 | 独立只读新会话、阻断、回流、修订、复审及实际写入已验证，见下 |
| C11 技术取舍、目录和文档治理 | 有实际 ADR、可编辑图和 Space/Git 权威路径 | 已交付，Space 查询及权威边界确认 |
| C12 安全权限与供应链 | 规范覆盖权限、凭据、锁与 CI 第三方代码，有项目实证 | live ruleset 和固定 Actions 已核对 |
| C13 运行维护与复盘 | 定义监测、归属、回滚及复盘改进指标，记录首轮限制 | [本轮审查与复盘](../engineering-standard-execution.md) |
| C14 版本管理与再采用 | 候选包按 Git 固定，可做目录内自洽检查；迁移证据来自未来真实项目 | 独立目录复制、本地校验和必要文件反例通过 |

## 决定、验证与收尾

方案或实现有新结果时更新本节与上表。当前决定使用 Git 工作区、现有 Make/CI、原生独立 Codex 审查和受控的文件证据。结构复杂度、兼容与回滚会写入 ADR。历史 #3 的检查只用于识别已验证基线。本任务完成信号为本轮证据齐备并交付独立 Draft PR，人工合并是后续决策。


### 独立方案评审及处置

用 Mac codex 0.167.0 的新建、临时、只读 `codex exec` 独立评审。输入只含任务和仓库入口，无设计会话历史。审查者核对实际基线及工作区，执行原只读状态命令，8 份文档引用通过，退出 0，无文件写入或外部连接。评审结论有条件通过，实施者接收并按下表落实。该结论对应方案及仓库基线，实施差异另审。

| 评审发现或验证要求 | 实施处置 |
| --- | --- |
| 指向 #3 的 upstream 不能隐式推送；候选与正式合并门禁需分开 | 显式推送同名专用分支，核对三点差异和 Draft PR base；记录 head、实际检出提交、运行及 job 日志 |
| 目录应可独立搬运，现有检查器可扩展 | 用同一脚本校验包内导航和技能链接，运行独立导出和失效/越界反例 |
| 客户端实际发现和图的实际渲染是必要证据 | 以项目级技能入口启动新 Mac 会话，执行真实恢复动作；以 GitHub 渲染或 Mermaid 解析检查文本源 |
| CLI、当前桌面权限和 Space 是独立能力 | 读取当前项目实际生效 CLI 层，记录桌面会话限制；Space 仅获知有权限的相关页面元数据，将权威规则留在 Git |
| CI 固定版本与供应链核对属不同证据 | 在项目接入页列锁、摘要、许可和检查边界，正式验证用本轮 CI；生产放行待项目既有门禁决定 |


### 本地候选初次验证

- Apple M4 / Python 3.12.16 运行 `make check`，39 个 Python 文件通过语法，23 个脚本测试通过，10 份项目入口和 13 份包文档链接与技能接入通过。系统 Python 3.9.6 可运行只读链接检查，完整检查使用已有 3.12.16。
- 旧检查器对额外失效包内链接返回 0。扩展后，单独复制包到临时目录校验通过，增加失效链接时退出 1；新增测试也覆盖越界、经符号链接指向项目资料和技能入口错配。
- `make smoke` 在临时目录使用原生 macOS ARM64 的现有 Python 3.12 环境和通过 SHA256 核对的 Temporal CLI 1.10.1。隔离回环端口，`1 passed`，原工作区与历史证据文件保持原状。
- Mac 的 `config/read` 解析出两项设置都来自项目层。`skills/list` 在任务 worktree 找到一项启用的 repo scope 接续技能，解析到包内源文件；main 对照未发现该技能。技能头部校验与示例 TOML 解析通过。
- 可执行性审查增加各领域的触发、失败和可复验映射。方案评审还需验证自动启动、失败阻断、可行动结果直接回流，及原设计者修订后放行。现有独立评审证据保留。

### 方案评审执行入口的新增设计

拟在项目决定需要独立方案评审的任务中，使用一次显式的实施入口进入实现阶段。入口自动调用现有 ChatGPT 登录的原生 Codex，启动全新只读、临时 reviewer，传入正式任务记录和本地 Git 基线，使用结构化结论；审查结果返回原设计 Agent。原设计 Agent 修订后重新进入同一入口，使用新的独立审查。主会话仍处理进度和交付。

触发方式比较了项目内工具钩子和一次命令入口。OpenAI 官方 Hooks 说明，工具钩子出错、超时或返回畸形内容时可继续执行，覆盖也受客户端和工具路径影响。选择直接把后续命令置于本地流程入口的成功分支，按真实退出状态阻断该入口。支持普通小改动沿用已有流程；项目约定明确何时使用方案关卡。GitHub CI 继续承担正式候选验收，项目不引入外部模型 API、GitHub 密钥或生产权限。

补充验收包括真实 reviewer 自动返回需修订、后续命令未启动、实施者更新计划、新 reviewer 独立通过并真正执行后续步骤。另覆盖工具失败、无结论、超时及期间候选变化。第一版部署和回退不改项目权限、远端规则集或已有评审流程。

### Mac 冷恢复结果（R1）

独立临时会话 `01a20700-5cba-76d2-9503-b3335a3e992a` 使用 `engineering-handoff`，自行定位根规则、长任务约定和本记录。核对 `codex/engineering-standard`、基线 `7ddb93e6…`、实际未暂存文件和授权，执行本记录的只读状态检查并取得退出 0。它保留 #3 证据的历史范围，正确指出方案关卡验证、后续代码审查和本次候选 CI 待完成，并明确回报恢复结束。

### 方案关卡设计复核

新增关卡由第二个新只读会话核对，提出三项实施条件。固定 Git 已提交文件和本次计划副本，拒绝其它未提交文件作为隐含依据；实际启动只读、不许提权的 reviewer，仅按显式调用者参数启动实施；一次运行只接收一份有效结果，非零、超时、取消、评审发现或候选变化均阻断。原设计 Agent 已采纳并实现这些条件。自动评审、反馈和修订后的真实链路是下一阶段单独的验收。

补充验收采用原生子代理优先、实际权限和回执合格后使用的原则。独立只读 CLI 可直接回流，人工启动和转交是有证据的后备方式。各端实测分开登记，低风险改动保持轻量。

### 当前候选方案 B · 接入完整可执行性审查

本次设计子步骤依据需求 1.0，仅实现当前任务的可执行性审查文档。仓库以当前提交为审查基线，保留先前项目规格、工作流与设置。首条获准实施命令使用本机 Python，把字面参数提供的 Markdown 以独占新建方式写入 `docs/engineering-standard-execution.md`。输入内容可从完整 argv 核对；文件存在时程序拒绝覆盖。通过后由原实施者补项目导航，验证链接、证据状态和候选 CI。回退方式是撤销本次审查页及其入口。

验收覆盖 C01–C14、原生子代理实际能力、CLI 后备与手工作法。新要求明确空任务、无有效报告和未解决阻断时应停止。任务未送达、评审异常、结果不完整、身份或输入版本不匹配及未解决的阻断、必要修正和前置实测假设都阻止写入。只接受新的评审会话按当前需求、计划和命令摘要明确放行。通过后仅执行已审查的 argv 一次。

实施命令返回非零或产生异常时，停止添加导航、暂存和提交。先核对目标文件是否已存在及其内容；仅在确认是本次命令从空目标独占创建的残留时，由实施者移除专属残留，再重新通过关卡。成功时逐字节核对新页与本次受审的 UTF-8 Markdown 内容，一致后将其接入项目说明和检查器入口。用 `python3 scripts/check_development_docs.py --task docs/engineering-standard-execution.md` 核对新页，再跑 `make check`。CI 页保留当前 head、实际 checkout SHA 和结果。未取得的 Work、桌面只读或跨项目结果标为待证。

#### 原设计者对候选 A 评审的逐项处置

候选 A 的评审会话 `01a20710-8972-77e0-8d98-97d2e2d75b13`，提交 `09b49e79232f26038b2fbe84ac58fbb0bb278740`，需求 SHA256 `e7de67fc73effa25f091f6de0e1d0778f8625c06477f000a3b9c6e7f567403ed`，计划 SHA256 `348720897afd37bb118e8aba4b3fc1887d779e74fcb69136854b276aa7b09b5a`。结论 `revise`，入口退出 2，目标文件未出现。

| 评审类别与意见 | 原设计者修订与复验 |
| --- | --- |
| 阻断：不完整报告时待决定是否放行，与原始需求冲突 | 改为缺失或无效报告、未送达及未解决的必要项一律停止。保留实际拒绝记录，候选 B 用新会话复审 |
| 必要修正：新页的链接与兼容性实测缺少验收位置 | 新页用现有检查器显式验证，之后进入默认检查。补充以下运行收据，完整 CI 关联当前候选 |
| 必要修正：写入中途中断后可能留下残留 | 本阶段明确停止、归属核对与仅回退本次生成物，成功后逐字节核对写入结果，再继续 |

候选 B 更改了方案哈希。候选 A 的意见保留为历史反馈；放行需要新的独立结论。两次请求将保持相同已提交需求和实施命令。

#### 本机兼容性运行收据

- ChatGPT 桌面应用 26.1117.41037。原生 `spawn_agent` 明确使用 `fork_turns: "none"`，`MJ-NATIVE-1123-A17` 收件回执显示实际读取了 `solution-reviewer` 角色文件、受控需求、任务计划和 ARM64 工作流。子代理独立计算上述需求 SHA256，首次读取的旧计划摘要为 `148ac0c9f86d206e92bcd3cc2de61a0b1b604a8dcf65570df1d6b7b4b0ce6afc`。`followup_task` 的回执 `MJ-NATIVE-FOLLOWUP-B62` 核对同一需求和两项项目默认，退出 0。创建空任务时，实际子代理反馈无任务并未动手，父实施流程无放行结论。
- 该协作工具没有自定义角色选择或只读设置字段，仓库延用已有项目默认配置。原生子代理实测在临时目录独占创建、回读并清除了合成文件，证明此次原生环境存在写权限。正式方案评审选用独立只读 CLI。
- Mac CLI 0.167.0 的兼容性启动回读为 `gpt-6.2-sol`、`openai`、`approval: never`、`sandbox: read-only`。独立临时权限探针 `01a2070a-57d7-72e3-b8fd-d2a063141901` 尝试创建合成文件，收到 `PermissionError`，退出 1，未留下文件。该证据覆盖当前启动方式，Work、其它模型和其它客户端版本需单独实测。


#### 候选 B 复审与启动结果

新会话 `01a20711-d11d-76a3-9282-b35f9b129833` 读取同一需求 1.0 和 Git 基线，独立核对候选 B。计划 SHA256 `35ad27612eb3d62a4caabf0758fcd776f5a1bb5a670b04744ec50e01c40463cb`，两轮命令 SHA256 均为 `457813dbf51f5e073ed79d771aa16af4855dbbed4098b1d642a118ce9193dc5b`。本轮返回 `pass`，入口复核候选后只启动一次授权命令，退出 0。实际生成[可执行性审查](../engineering-standard-execution.md)，初始内容与受审字面参数逐字节一致；随后补入原生空任务实测和配置回读结果。

#### 代码审查处置

独立代码审查检查了完整的通用包和接入，发现候选事件、固定材料、实施命令绑定和进程取消存在缺口。原实施者修复并复审，新增 Git blob 字节、终态乱序、重复键、命令状态、实际子进程组、超时和启动窗口取消反例。复审再发现形状合法的通用回执仅凭路径即可通过，已增加可与需求、方案及角色原文核对的读取回执及负例。前两次真实方案会话作为完整链路证据保留，收紧后的入口另做实际复验。
