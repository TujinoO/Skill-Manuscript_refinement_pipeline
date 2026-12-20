# Manuscript Refinement Pipeline

**当前版本：2.11.0｜模块接口：1.0｜兼容已有状态 schema：1.3**

面向已有学术论文的模块化精修 skill。可以独立处理章节、图件、引用、语言和专项核查，也可以执行 L0–L12 的完整证据门禁流程。按请求选择最小完整任务，保留真实来源、用户授权、版本与可核查交付。

绘图模块 **1.9.0** 融入 [figures4papers 的核心方法](references/figures4papers-integration.md)：样式与布局分层、独立图例区、统一颜色语义、稳定面板标签和按毫米导出，并补充年份地图、情景年度值/增量双块、地图与趋势组合、SHAP归因图阵的专项规则。新增可运行的 [组图工具](scripts/figure_composition.py) 与 [四类合成演示](scripts/figure_composition_demo.py)，可复用共享色标、图例、双轴布局与导出诊断。示例不含论文数据；来源固定版本和CC BY-NC 4.0归属单独记录，不照搬超大画布、逐格自动缩放或装饰性误差带。

```powershell
python -B -X utf8 scripts/figure_composition_demo.py --output output/my-composition-demo --width-mm 240
python -B -X utf8 scripts/figure_composition_self_test.py
```

`--output` 使用新目录；240 mm仅为演示尺寸。生成四套 PNG/PDF/SVG、全部合成数据和逐图导出诊断。正式任务以期刊实际尺寸和真实数据重新绘制并检查。

绘图模块 1.8.0 将[素材库深度迁移](references/figure-reference-transfer.md)落实到数据表达、配色和构图：按数据结构跨领域查图、查看具体面板、比较表达方案、绑定真实字段与颜色角色，再用实际成图验证迁移。支持按数据任务检索与分页/分散接触表浏览，避免只看最前面的熟悉图号。人工精选优先，其他Nature图作显式历史回查，地学主题资料作为补充；人工偏好不等于科学或来源核验。

新增[小倍图与高密度综合图规则](references/scientific-small-multiples.md)：把同型不同数据的图阵作为优先试排方案，区分因子交叉矩阵与单因素换行；明确共享尺度、图例、逐格来源、缺失/失败展示、真实尺寸和双重审核。允许规则阵列本身承担主图，不强制hero或因格子多移入补充。已从人工精选N0056、N0249、N2333与N0906的可见部分提炼结构经验，并增加small-multiples检索入口。

“紧凑饱满、相关小图成组、流程阶段内组合展示”仍是[默认构图偏好](references/figure-design-style.md#紧凑饱满与小图组合的默认偏好)。独立白盒与黑盒审核分别检查饱满度、小图组合与实际尺寸可读性，记录具体问题或简化理由；高总分不能替代这些必答项。

绘图模块 1.4.0 将 [Python/R/MATLAB 绘图库与代码示例](references/plot-library-workflow.md) 纳入每次绘图：匹配科学问题、检查具体示例、适配真实数据，并按同数据和最终尺寸比较改进。MATLAB 是按需选择的制作工具，不增加所有任务的必需依赖；正式图件仍需独立审核。

绘图模块1.2.0补充了 [图型、构图、配色与配图规则](references/figure-design-style.md) 和 [六套起始色板](references/figure-palettes.json)。新图先查真实参考、按比较问题选图，再确定背景/类别/连续量/强调的色义；风格修订优先修正大面积装饰着色，保留数据映射、真实图像与清晰对比。用 `python scripts/figure_style.py preview --output <new.svg>` 可生成无研究数据的配色预览。

## 从哪里开始

- [任务入口](SKILL.md)：什么时候使用、如何选择范围。
- [模块维护指南](references/module-maintenance.md)：以后针对某个论文环节更新哪份文件、怎样回归验证。
- [模块注册表](references/module-registry.json)：模块版本、输入输出、候选技能和影响关系。
- [公共请求/结果接口](references/module-interface.md)：可机器校验的交接格式。
- [完整流程](references/workflow.md)：全稿任务的 L0–L12；专项工作不用伪造这些阶段。

## 功能模块

| 模块 | 负责什么 |
|---|---|
| intake | 材料盘点、任务范围与缺口 |
| argument | 定位、贡献、章节职责和段落逻辑 |
| integrity | 数字、公式、术语、引用对象与候选扫描裁决 |
| evidence-statistics | 实验单位、统计方案、唯一结果来源 |
| references | 文献检索缺口、元数据和引用语境 |
| review | 独立科学审稿、复审与修改闭环 |
| revision | 已授权的科学内容和结构修订 |
| figures | 定量图、逻辑图、可编辑组装和独立 QA |
| language | 中英文表达、翻译与英文论证重建 |
| format-render | 格式转换、编译、排版和逐页验证 |
| delivery | 当前请求范围内的交付清单与包 |

章节契约独立放在 [references/sections](references/sections)：标题/摘要、引言、方法、实验设计、结果、讨论、结论、图表/图注、数据与声明。写作和审查共用相同章节标准；它们不是另外九套流水线。

## 常见调用

```text
使用 $manuscript-refinement-pipeline，只优化引言的研究缺口和贡献逻辑。
采用 section_task，调用 argument，保留现有引用和科学边界。
```

```text
只润色这段英文摘要，保护全部数字、术语和结论强度。
不要重建全稿，不要把专项完成称为投稿就绪。
```

```text
使用 figures 模块修改这张方法图及图注，保留真实数据来源和可编辑对象。
不重跑模型实验；检查实际图件范围内的语义、来源和最终尺寸。
```

```text
执行 full_pipeline + standard 完善整篇论文。
科学事实与缺失证据明确记录；已授权范围内连续执行，新的科学决策再与我对齐。
```

```text
使用 manuscript-refinement-pipeline 的写作质量组合：
先用 anti-defensive-writing 压缩免责声明和自我贬低；
再用 paper-audit 检查过度主张、证据不足和投稿风险；
英文稿随后用 nature-polishing；最后按需用 no-ai-slop 清理通用 AI 套话。
保护数字、公式、术语、引用、因果强度和必要限定，不增加原文没有的事实。
```

## 模块接口工具

仅用 Python 标准库；推荐 Python 3.10+。实际文档渲染、统计或外部文献工作需要相应技能和运行环境。

```powershell
python -B -X utf8 scripts/module_contracts.py list
python -B -X utf8 scripts/module_contracts.py show language
python -B -X utf8 scripts/module_contracts.py plan --scope section_task --module language --section title-abstract
python -B -X utf8 scripts/module_contracts.py validate-request REQUEST.json
python -B -X utf8 scripts/module_contracts.py validate-result RESULT.json --request REQUEST.json
```

请求包含范围、操作、源/目标语言、来源与实际使用指令的哈希、真实用户授权、保护事实、输出及验收。结果包含产物哈希、检查证据、变更、影响模块和剩余问题。工具会拒绝已有输出、陈旧来源、不匹配的操作、伪造的专项阶段和不完整的完成报告；结构校验不能证明科学有效性或真实授权。

## 全稿状态机

| 阶段 | 工作 |
|---|---|
| L0 | 来源、版本和初步论证盘点 |
| L1–L2 | 完整性核查和证据、统计、文献修复 |
| L3–L4 | 独立评审、意见合并与范围决策 |
| L5–L6 | 科学修订和回归冻结 |
| L7 | 适用图件与独立 QA，或有证据的无图件声明 |
| L8–L9 | 英文论证就绪、语言与排版 |
| L10 | 修改闭环和独立复审 |
| L11–L12 | 最终内容/页面门禁与交付 |

`pipeline_state.py` 保留原 CLI，阶段/角色/产物常量在 `pipeline_rules.py` 单独维护。直接新建只支持 L0，以及具有实际来源清单的 L10/L11 接纳；其他无状态专项工作走模块接口。

```powershell
python -B -X utf8 scripts/check_skill_dependencies.py --profile writing-stack --json
python -B -X utf8 scripts/pipeline_state.py init --state PAPER_WORKFLOW/pipeline_state.json --project-id my-paper --source FROZEN_SOURCE --publication-track chinese --source-language zh --target-language zh
```

该 profile 会同时检查四个适配器；缺少可选的 `no-ai-slop` 时返回 `MISSING`，组合流程仍可完成其余有授权且可用的步骤。

旧的 quick/standard/strict/audit-only 依赖 profile 仍可用，包含历史兼容依赖。新任务按实际适配器选依赖，顶层不再启动 academic-pipeline 的另一套状态机。自定义 preflight `--root` 对应初始化 `--dependency-root`；CODEX_HOME 被识别。详见 [状态和命令](references/state-schema.md)。

## 本次主要修正

- 统一 11 个功能模块接口、9 类章节契约和按范围加载的入口。
- quick G4 使用与复审不同实例的 paper-audit 综合；补齐 nature-data 依赖。
- 无图件可用独立、候选绑定的 N/A 记录通过 L7 适用性，不制造空图或假 G3。
- 图件呈现返工可凭当前独立报告回 L7；科学修改仍须重新科学核查。
- 结构/语言/期刊授权可选绑定明确 scope，避免相同范围仅换版本就重复请求确认。
- Typst 支持源文本候选扫描，编译和页面检查仍单独验收。
- 正式数值仿真使用 numerical-simulation 并要求代码、配置、假设与边界；原型 simulated 仍禁止作为正式证据。
- 图件按定量、逻辑或单面板类型处理不适用维度，不要求概念图虚构统计量。
- 源语言与目标语言分开，已有英文稿不需要中文中间版本。

原有真实数据综合图、可编辑 PPTX、字体约束、来源追溯与独立图件范围的改进均保留在对应参考中。

## 验证与定向优化

```powershell
python -B -X utf8 scripts/module_contracts.py validate-registry
python -B -X utf8 scripts/module_self_test.py
python -B -X utf8 scripts/self_test.py
```

[行为场景](evals/module-scenarios.json) 提供每模块的有界任务和缺失证据样例。更新某一模块时，修改所属契约和版本，再增加具体真实用例及验收，而不是把个案规则叠加到所有环节。对 GPT-6 的性能收益仍需要同条件对照；本次未训练模型权重或向外部训练服务上传论文。

## 文件保护与迁移

不批量删除、不覆盖原稿、不重置已有 Git 修改。升级前工作树已打包留存；恢复和当前安装关系见 [维护指南](references/module-maintenance.md)。旧报告和旧哈希不被改写成新通过。安装后保留 SKILL.md、agents、references、scripts、evals 的相对结构。

本地打包不等于外部投稿授权。只有实际完成的请求和检查范围可以报告完成。

## 写作与图件专项强化（2.3.0）

写作采用 [自然学术表达](references/writing-natural-prose.md)、章节契约与 [结果分析指南](references/results-analysis-writing.md)，重点保护具体观察、真实比较、条件与作者判断。图库通过 [本地素材适配器](references/adapters/local-figure-library.md) 按需检索，实看原图后借鉴 [图型经验](references/figure-patterns.md)。

防御性表达、英文投稿润色和通用 AI 套话清理按 [写作质量组合流程](references/writing-quality-stack.md) 处理。该组合可以作为局部语言任务使用，也可以在 G3 后的 L9 表达路线中使用；paper-audit 的只读审查和 L10/L11 门禁仍然独立。

```powershell
python -B -X utf8 scripts/figure_library.py search --category 06 --query 岩芯 --limit 5
python -B -X utf8 scripts/figure_library.py inspect --id EN02_F7 --id N2410
```

数据分析、主文/补充图、淡雅视觉、中英文一致与可编辑PPT重绘等要求见 [论文—图件生产约定](references/paper-figure-production-brief.md)。约十张图、4×6排列、Cartopy/Frykit及模型替换均是按任务选择的方案，非全局强制步骤。
