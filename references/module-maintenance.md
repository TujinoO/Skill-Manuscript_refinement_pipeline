# 模块维护、定向优化与回归指南

2026-11-15 绘图定向更新：pipeline 2.11.0、figures 1.9.0，接口1.0与状态1.3不变。新增 [figures4papers 方法融入](figures4papers-integration.md)、固定来源记录、`figure_composition.py`、四类合成演示与功能自测；注册表维护新引用、验收和行为场景。已安装skill仍通过 Junction 指向本仓库，更新直接生效。修改前工作树文件、哈希与差异保存在 `audit-output/figures4papers-20261115/`；原有未提交修改保持。渲染示例和功能回归不构成模型对照评测或真实地图/SHAP科学验证。

本 skill 将三个维度分开：**L0–L12 流程阶段、11 个功能模块、9 类论文章节契约**。定向优化时先找到规则归属，再修改对应文件；不必重写整个 skill。

## 规则的唯一归属

| 想改什么 | 应更新的地方 | 不应重复维护的地方 |
|---|---|---|
| 任务是否触发、最小工作范围 | SKILL.md、routing.md | 不把所有功能细节重新塞进入口 |
| 模块 ID、版本、输入输出、候选技能、影响关系 | module-registry.json | 不在每份提示词手写同一张清单 |
| 单个功能的方法和验收语义 | modules/对应模块.md | 不在 workflow 中复制完整专业教程 |
| 引言/方法/结果等章节质量 | sections/对应章节.md | 写作与审稿共用，不各立一套冲突标准 |
| 全稿合法阶段、角色、必需产物 | scripts/pipeline_rules.py | 不是靠修改说明文字来改变状态机 |
| 状态持久化、验证与 CLI | scripts/pipeline_state.py | 保持对已有 1.3 状态的兼容 |
| 专项请求和结果的结构校验 | scripts/module_contracts.py | 不用 validator PASS 替代科学审查 |
| 文件格式和下游接口适配 | adapters/、dispatch-contracts.md | 不让下游总流水线接管本任务 |
| 真实来源、授权、独立审稿、图件类型 | policies/ | 科学保护不因模型升级而删除 |
| 改进示例和可观察行为 | evals/module-scenarios.json、模块回归测试 | 不以标题/措辞匹配代替质量评估 |

## 功能模块与常用章节

| 模块 | 重点维护的论文工作 |
|---|---|
| intake | 材料盘点、研究边界、任务范围 |
| argument | 定位、摘要/引言、章节逻辑、讨论/结论 |
| integrity | 数字、公式、缩写、术语、图表/引用一致性 |
| evidence-statistics | 方法、实验设计、结果和不确定性 |
| references | 相关工作、引言/讨论的文献支持 |
| review | 独立审稿、复审、修改闭环 |
| revision | 已授权的科学内容与结构修订 |
| figures | 图表、图注、定量/逻辑/混合图件 |
| language | 中英文表达、翻译和英文论证重建 |
| format-render | Word/LaTeX/Typst、PDF 与逐页 QA |
| delivery | 数据/代码/声明和请求范围内的交付 |

## 一次定向更新怎么做

1. 写清真实失败或新的需求，例如“引言的研究缺口不明确”，并保留一份冻结输入。不要把某次个案参数变成所有论文的默认值。
2. 找到 owning module 和章节契约。本例优先改 argument + sections/introduction.md，引用问题才联动 references，表达问题才联动 language。
3. 保留一个修改前快照。记录原始用户需求、期望行为、保护事实、允许变更和明确失败条件。脱敏外部评测材料；不能把用户论文自动上传用于训练。
4. 修改最小必要规则，调整模块语义版本。只有公共接口变化才升 interface major；单模块方法改善不要求所有模块换版本。更新 registry 与实际修改的模块卡版本。
5. 在 evals/module-scenarios.json 增加具体实例和期望不变量。通用场景是种子，不是已经跑过的模型实验。保存专家裁决，不向独立评审泄露期望答案。
6. 运行结构和相关行为测试，检查文件链接和模块依赖。若影响 full pipeline，另跑现有状态机自测。
7. 比较同一模型配置、同一材料和同一工具环境下的修改前后结果：质量、事实保护、范围外工作、非必要确认、耗时、工具调用和可获得的 token。必要场景重复运行；不能凭单次结果声称“更强”。
8. 冻结新结果、差异与验收证据。只重验受影响模块；全稿门禁仍绑定当前真实候选，不篡改旧报告。

## 命令

```powershell
python -B -X utf8 scripts/module_contracts.py list
python -B -X utf8 scripts/module_contracts.py show argument
python -B -X utf8 scripts/module_contracts.py plan --scope section_task --module argument --section introduction
python -B -X utf8 scripts/module_contracts.py validate-registry
python -B -X utf8 scripts/module_self_test.py
python -B -X utf8 scripts/self_test.py
```

模块请求与结果分别用 validate-request / validate-result 验证。后者仍需结合人工或模型实际内容检查，不是文字质量检测器。

## 来源绑定与旧状态

请求必须记录 registry、模块契约和本轮实际使用文件的哈希；完整流程派发支持 --instruction-file。引用/脚本内容改变会让相应绑定失效，不能只检查 SKILL.md 本身。重复技能选择使用同一根配置与确定路径；自定义 preflight --root 对应 init --dependency-root。

状态 schema 1.3 保留；历史 academic-pipeline 角色继续识别，新运行使用本地单一编排器。旧记录没有的模块哈希、授权范围或审查事实不会被自动补写。旧流程想继续使用旧规则，应使用升级前完整快照；采用新规则时先核查兼容性和受影响证据。当前工具检测变化，但不自动复制或迁移所有外部技能版本。

## 回滚与文件保护

本次修改前快照位于 audit-output/2026-09-11/before-modularization-001351.zip，对应 JSON 保存原文件哈希及已有 git 修改状态。它保留了 1.4.1 工作树，而不只是 Git HEAD。已安装 skill 是本仓库的 Junction，所以仓库内容直接影响下一次调用。

如需回滚，先保留当前新版本，再从快照恢复明确需要的旧文件并逐文件校验；新增模块可以保留为未引用材料，不要通过批量删除清理目录。仓库不自动提交、推送或重置任何用户修改。

## “训练”的含义

这里提供的是模块提示词、章节标准、行为样例及可重复验证接口，可用于持续调整 skill。它没有更新 GPT-6 的模型权重，没有启动 fine-tuning，也没有将论文发送到外部训练服务。模型级训练属于独立任务，需要另外的数据方案、接口和明确授权。

## 写作/图库定向维护（2.1.0）

表达规则维护 writing-natural-prose.md；章法维护 sections/；分析到论证维护 results-analysis-writing.md；写作来源定位在 writing-evidence-map.md。图库位置只维护 adapters/local-figure-library.json，图型原则在 figure-patterns.md，少量实际看过的观察卡在 figure-exemplars.json。新增图卡必须绑定真实ID/哈希并记录查看深度，不能仅根据题名生成画面观察。

本轮修改前工作树保存在 audit-output/specialization-20260911/before-specialization-v2.0.0.zip 与 before-specialization.json；指定的page_checks写作源文件和外部图库均保持只读。公共请求/结果schema 1.0及全稿状态schema 1.3保持不变；5个相关模块和8类章节契约升级为1.1.0。

## 图型与风格定向维护（2.2.0）

图型选择、版式、色义和配图方法维护在 [figure-design-style.md](figure-design-style.md)；可调用色值唯一维护在 [figure-palettes.json](figure-palettes.json)，读取/对比诊断/无数据预览用 `scripts/figure_style.py`。当前仅 figures 模块从1.1.0升到1.2.0，公共接口1.0与全稿状态1.3保持不变。下游专业技能文件不作全局修改，通过本任务契约传递确定的设计。

本轮复看30张图（24张新增），新增24张观察卡，累计50张可检索图卡；与前轮清单合计84张不同参考。外部图库及原索引保持只读。8个新行为场景保存在 evals/module-scenarios.json；这些是后续模型行为评测用例，不等于已经完成对照实验。相关工具检查运行 figure_style_self_test.py、figure_library_self_test.py 和 module_self_test.py。

修改前快照：`audit-output/figure-style-20260913/before-figure-style-v2.1.0.zip`；来源记录、变更范围和检查报告保存在同目录。快照保留修改前工作树中的已有修改。没有改变流程状态机或其他功能模块，也没有执行删除、提交或推送。

## 写作质量组合定向维护（2.3.0）

新增 [写作质量组合流程](writing-quality-stack.md)，把 `anti-defensive-writing`、`paper-audit`、`nature-polishing` 和可选的 `no-ai-slop` 组织为有边界的语言/审查适配器。它们不改变公共请求/结果接口或既有状态 schema；完整流程只在 G3 后的 L9 使用表达组合，L1/L3/L10/L11 的 `paper-audit` 仍按独立审查和门禁规则运行。

本次同步更新 `language` 模块至 1.2.0、`review` 模块至 1.1.0，增加 `writing-stack` 依赖检查配置、L9 可用的语言生产者和两个缺失技能行为场景。`no-ai-slop` 未安装时必须记录 `skipped: unavailable`，不能把依赖缺失包装成已完成的润色。验证至少运行 `module_contracts.py validate-registry`、`module_self_test.py`、`self_test.py` 和 `skill-creator` 的 `quick_validate.py`。

## 自然学术表达与逐句批注定向维护（2.4.0）

按用户授权补充自然段连贯、证据支持的直接结论，以及逐句中英文批注契约。`language` 模块从 1.2.0 升至 1.3.0；公共接口 1.0 和全稿状态 1.3 不变。规则由 `writing-natural-prose.md`、`writing-quality-stack.md`、`sentence-review-and-comments.md` 分别维护，外部来源和取舍集中于 `writing-supplements.md`。

修改前快照 `audit-output/writing-refinement-20261016/before-writing-refinement-v2.3.0.zip` 保留本轮涉及的现有技能文件及已有工作树内容；清单保存哈希和 git 状态，另保留修改前 diff。既有 audit-output/output 保持原处不改，未执行删除、提交、推送或新技能安装。

新增行为场景覆盖未改句译文、拆并句映射、防御性表达与证据边界、学术术语和总结、核心主线与负结果、投稿信息缺项。接口回归和 skill-creator 校验分别记录；场景声明并不等于已经完成独立模型评测或证明质量提升。


## 图形摘要教程与实例定向维护（figures 1.3.0，2026-10-22）

用户指定三篇教程并授权吸收进本 skill。新增 [图形摘要设计与验收](graphical-abstract-design.md)，覆盖真实读取与来源归档、中心信息、拓扑与不等大视觉层级、实例迁移、失败生成案例、当前期刊工具政策、实际展示尺寸与 TIFF 验收。只升级 figures 模块至 1.3.0；pipeline 2.5.0、公共接口 1.0 和状态 schema 1.3 保持不变。

修改前五个现有文件的快照与哈希、三篇正文、37 张教程原图、学习记录和检查结果位于本次用户工作区 `GSF图形摘要_20261022/` 下。教程图仅供本任务学习，没有并入 skill 资产或论文证据。新增七个 `figures-ga-*` 行为场景；结构验证和已有回归通过不能代替这些场景的独立模型对照评测，也不证明图件符合某一出版方的个案认定。未进行模型权重训练、删除、提交或推送。


### 丰富复合图的用户偏好补强（2026-10-23）

在 figures 1.3.0 的本轮图形摘要更新中，按用户新指示补充 N2140 类丰富复合图条件流程：逐幅小图记录科学职责、真实源文件、绘制/裁剪方式、最终尺寸和可编辑范围，逐图打磨检查后组装；用多尺度实物、数据、机制、案例和结果构成真实视觉层次。不能只套分栏框、巨字和简单表格，也不以文字、装饰或假数据图填充。用户需要作者调整时可先交付可编辑 PPTX 审核版，再定稿 TIFF；审核版不提前称投稿 ready。

这是用户指定风格下的可复用方法，不成为所有图形摘要的硬性样式，也不额外增加已授权定稿的确认环节。新增三个具体行为场景，模块版本仍为 1.3.0。修改前四文件快照、独立本次检查日志和变更后哈希保存在该用户任务 `GSF图形摘要_20261022/skill_rich_composite_*`。旧教程学习报告和旧验证记录继续保留，后者仅对应旧快照；本次结构和回归检查不替代独立行为评测。
