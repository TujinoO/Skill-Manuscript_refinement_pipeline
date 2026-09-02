# Manuscript Refinement Pipeline

面向学术论文全流程精修的证据优先、版本冻结、独立审稿与门禁化交付 Codex Skill。

> **当前版本：1.4.0**
> 这不是一个“把文字润色得更漂亮”的单步工具。它先冻结原稿和证据，再依次处理完整性、统计与引用、独立审稿、问题账本、可追溯修订、图件、语言、排版和最终页面检查。缺失证据会标记为 `AUTHOR_INPUT_NEEDED`，不会被自动补写。

## 核心理念

优先级固定为：

```text
事实正确
> 证据充分
> 方法与统计有效
> 论证清晰
> 图件真实
> 英文流畅
> 格式美观
```

本 Skill 强制执行以下边界：

- 冻结并哈希每轮审查使用的准确版本；
- 审稿人只读，不能一边审查一边修改同一份稿件；
- 任意一条可复现的 `P0/Critical` 问题都能阻断后续流程；
- 全文、表格、图件、摘要和结论中的数字来自同一个结果账本；
- 科学证据未冻结前，不启动完整 SCI 英文重建或正式结果图生成；
- 修改采用问题 ID 驱动的局部补丁，结构性重写必须获得作者确认；
- 源码/结构检查和逐页渲染检查是两个独立门禁；
- 不编造数据、文献、实验、软件版本、标识符或期刊要求；
- `simulated`、`layout-placeholder` 和结果型 AI 生成内容只能保留为原型，不能充当正式证据。

## 适用任务

- 中文核心或 SCI 论文的系统审计、修改与投稿前检查；
- DOCX、PDF、Markdown、Typst、LaTeX 或纯文本稿件；
- 公式、缩写、术语、图表、引用、数字和结论一致性检查；
- 多路线独立同行评审与意见合并；
- 逐段润色、降低机械化表达，同时保护事实和论断强度；
- 统计、文献、数据可用性和复现材料审计；
- 定量图、架构图、流程图、研究路线图、框架图和可编辑 PPTX；
- 版本中断后的状态核验与安全恢复；
- 最终 DOCX/PDF/LaTeX 源文件及逐页排版门禁。

不适用于孤立的一句话改写，也不能用于虚构缺失证据。

## 工作模式

| 模式 | 适用场景 | 行为 |
|---|---|---|
| `plan` | 只需要流程、工作量或派发方案 | 只读盘点并给出阶段计划，不修改论文 |
| `execute` | 要求审查、修改、翻译或投稿准备 | 执行到门禁、作者检查点或指定终点 |
| `resume` | 已有 `pipeline_state.json` 和历史产物 | 先验证状态与冻结哈希，再继续合法阶段 |
| `status` | 查询完成项、阻断项和下一步 | 只读报告状态，不修改稿件 |
| `audit-only` | 只要审稿意见，不授权修改 | 完成冻结、完整性审计和独立评审后停止 |

强度分为：

- `quick`：针对性门禁、一次修订路线和最终复核；
- `standard`：默认配置，包含三条独立审稿路线和完整回归检查；
- `strict`：增加目标期刊、文献、数据可用性、复现性和更强验证，完整科学修订最多两轮。

发表轨道分为：

- `chinese`：保留中文科学稿，跳过 L8 SCI 英文重建；
- `sci-english`：在科学冻结后重建英文论证；
- `bilingual`：分别保留门禁化中英文版本。

只有用户明确面向英文/SCI 投稿时，才默认进入 `sci-english`。

## L0–L12 状态机

| 阶段 | 主要任务 | 关键产物或门禁 |
|---|---|---|
| L0 | 盘点、保留原稿、冻结版本、建立定位与论证契约 | M00、哈希清单、G0 材料门禁 |
| L1 | 确定性完整性与一致性候选扫描 | G1 完整性门禁 |
| L2 | 修复证据、统计、公式定义和参考文献 | M01、统计计划、唯一结果账本 |
| L3 | 多路线独立审稿 | 同一冻结版本上的只读报告 |
| L4 | 合并意见并形成可执行问题账本 | G2 作者范围确认 |
| L5 | 按内容→结构→表达→压缩分离修订 | M02、补丁、应用报告、回复矩阵 |
| L6 | 数字、公式、统计、引用和论证回归 | G3 科学冻结 |
| L7 | 语义图优先的图件生产与独立 QA | Figure Contract、构建清单、导出、验证与 QA |
| L8 | 重建 SCI 英文论证结构 | M03、作者确认的英文结构 |
| L9 | 轨道对应的语言、格式和页面准备 | M04、语义与读者负担回归 |
| L10 | 独立复审并检查新回归 | G4 复审门禁 |
| L11 | 从头执行最终内容门禁和逐页门禁 | G5_CONTENT 与 G5_PAGE |
| L12 | 交付已通过门禁的不可变包 | M05 与作者提交授权 |

合法回路会将问题送回其真正来源。例如数据泄漏回到 L2，局部论证问题回到 L5，页面问题回到 L9；修复后必须重新经过所有受影响门禁，不能只改最终句子。

## 独立审稿

`standard` 和 `strict` 在 L3/L10 使用三条相互隔离的路线：

1. `academic-paper-reviewer`：期刊匹配、方法、领域、跨学科可读性和反方压力测试；
2. `nature-reviewer`：原创性、重要性、广泛兴趣、技术可靠性与证据边界；
3. `paper-audit`：确定性冲突、过度声明、评估公平性和复现性。

三条路线读取同一冻结稿件，不在完成前互看报告。编排器只在 L4 合并和裁决问题，不以多数票消除有证据的少数意见。

## 图件路由与门禁

- 架构图、流程图、研究路线、实验逻辑、可编辑 PPTX 和混合组装：`research-figure-design`；
- 来自冻结数据的定量/统计图：`nature-figure`；
- 独立真实性、可读性、无障碍和最终尺寸检查：`scientific-visualization`。

正式图件至少需要一一对应的：

1. `figure_contract`；
2. `figure_build_manifest`；
3. `figure_export`；
4. `figure_package_validation`；
5. `figure_qa`。

信息密度采用 7 个 0–3 分维度，总分至少 **18/21** 且不得触发否决项。空洞流程图、无法追溯的关键数字、不公平对比、最终尺寸不可读，以及隐去失败/人工交接的图件均不能通过。

图件包结构检查命令：

```powershell
python scripts\figure_package_validate.py FIGURE_BUILD_MANIFEST.json `
  --output FIGURE_PACKAGE_VALIDATION.json
```

该验证只证明结构、路径、哈希和角色绑定符合约定，不证明科学真实性或美学质量。

## 仓库结构

```text
manuscript-refinement-pipeline/
├─ SKILL.md
├─ agents/
│  └─ openai.yaml
├─ references/
│  ├─ workflow.md
│  ├─ dispatch-contracts.md
│  ├─ gates-and-recovery.md
│  ├─ state-schema.md
│  ├─ issue-ledger-schema.md
│  ├─ writing-and-argument-contracts.md
│  ├─ manuscript-integrity-and-language.md
│  ├─ figure-information-density.md
│  ├─ logic-framework-mixed-visual-composition.md
│  ├─ prompt-templates.md
│  └─ example-scenarios.md
└─ scripts/
   ├─ pipeline_state.py
   ├─ check_skill_dependencies.py
   ├─ manuscript_integrity_scan.py
   ├─ writing_contracts.py
   ├─ figure_package_validate.py
   └─ self_test.py
```

脚本仅使用 Python 标准库；真正执行完整流程时，还需要相应的下游 Skills 和文档/图件运行环境。

## 安装

需要 Python 3.10 或更高版本。

```powershell
git clone https://github.com/TujinoO/Skill-Manuscript_refinement_pipeline.git
Set-Location Skill-Manuscript_refinement_pipeline
python -X utf8 scripts\self_test.py
```

作为 Codex Skill 使用时，将完整目录放入个人 Skills 目录，并保持 `SKILL.md`、`references/`、`scripts/` 和 `agents/` 的相对结构不变。

## 依赖检查

在启动项目前检查目标强度需要的下游 Skills：

```powershell
python -X utf8 scripts\check_skill_dependencies.py --profile standard --json
```

可选 profile：`audit-only`、`quick`、`standard`、`strict`。检查器会确定性选择具体 `SKILL.md` 路径和 SHA-256；不要在流程中途静默切换同名 Skill。

本仓库当前的本机验证结果为：

- `SELF-TEST PASS`；
- `standard` 依赖检查 `missing: []`；
- 该结果只反映验证时的本机安装状态，其他机器仍须重新检查。

## 快速开始

### 1. 选择最小模式

完整执行示例：

```text
使用 $manuscript-refinement-pipeline 的 execute + standard 模式完善这篇初稿。
冻结原稿，从证据门禁开始，在每个作者检查点暂停，不得编造缺失数据或引用。
```

只读审稿示例：

```text
使用 $manuscript-refinement-pipeline 的 audit-only + strict 模式，
让三条审稿路线独立读取同一冻结版本，合并为带验收测试的问题账本，不要修改稿件。
```

### 2. 初始化状态

状态文件应放在工作流目录，而不是冻结源目录中：

```powershell
python scripts\pipeline_state.py init `
  --state D:\Paper_Project\paper_workflow\pipeline_state.json `
  --project-id my-paper `
  --source D:\Paper_Project\manuscript.docx `
  --mode execute `
  --intensity standard `
  --publication-track chinese
```

初始化不会覆盖现有状态或源稿。恢复工作前必须验证状态和冻结产物哈希。

### 3. 运行只读完整性扫描

```powershell
python scripts\manuscript_integrity_scan.py FROZEN_SOURCE `
  --contract OPTIONAL_CONTRACT.json `
  --format json `
  --output NEW_SCAN_REPORT.json
```

扫描器只生成候选。正则命中不是自动错误，零命中也不代表 PASS，必须由有权限的审计路线结合上下文裁决。

## 强制作者检查点

- `G2_AUTHOR_SCOPE`：确认定位、贡献、可行分析、接受/拒绝的问题、局限和图件计划；
- `STRUCTURAL_REWRITE`：移动或重写整节、改变论文类型或方法叙事前确认；
- `ENGLISH_STRUCTURE`：完整英文写作前确认一行贡献、章节职责、段落地图和术语；
- `TARGET_JOURNAL_CHANGE`：期刊变化影响文章类型、篇幅或声明时确认；
- `SUBMISSION_AUTHORIZATION`：进入不可变交付包前确认。

`SUBMISSION_AUTHORIZATION` 不自动授权向期刊、邮箱或外部系统实际提交；外部提交必须由用户另行明确要求。

## 完成边界

只有请求范围内的阶段全部完成且门禁通过，才能报告完成。一个完整 L12 包应包含冻结源、版本与哈希清单、问题账本、修订补丁、回复矩阵、事实/术语/公式/图表/引用登记、统计与文献报告、可复现图件包、清洁源文件、最终 PDF、内容门禁、页面门禁、剩余局限和提交清单。

以下情况不能称为“可投稿”：

- 只做了局部润色或机械清理；
- 只通过编译、文本提取或包结构检查；
- 没有逐页渲染检查；
- 仍有 P0/P1 或关键证据缺失；
- 正式图件使用模拟、占位或结果型生成内容；
- 目标期刊尚未确定，却声称通过期刊特定要求；
- 尚未获得作者最终提交授权。

## 说明

本 Skill 用于组织可复现、可审计的论文改进流程，不替代作者对数据、研究伦理、署名、声明、投稿和科学结论承担的责任。
