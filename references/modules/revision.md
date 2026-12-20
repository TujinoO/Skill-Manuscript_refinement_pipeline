# revision — 落实已授权的科学内容与结构修订

接口版本：1.1.0。结构字段以 [module-registry.json](../module-registry.json) 为唯一维护来源；公共请求/结果格式见 [module-interface.md](../module-interface.md)。本页负责语义执行约定。

## 职责边界

本模块负责落实已授权的科学内容与结构修订。流程阶段是调用位置，不是本模块自行开启的另一套流水线。只处理当前请求提供的范围，未知来源明确列出。

输入角色：target_text, approved_issues_or_request, protected_evidence。完整性由当前操作决定：plan/status 可以仅用请求与已有材料；生产或审查至少需要冻结的实际文件。可选补充上下文不应变成无条件阻断项。

可生成的产物种类、候选生产/检查技能和受影响模块均查询注册表，不在其他提示词复制一套清单。候选技能按子任务选择，不要求全部调用。

## 执行与验收

与相应章节卡共用质量标准；在已有授权内修订逻辑、具体性和英语，不强制对小任务拆成固定轮次。科学事实和段落流畅同时保护，按 [自然学术表达](../writing-natural-prose.md) 修订。整篇中英文生产或方法探索时，按实际范围使用 [论文—图件约定](../paper-figure-production-brief.md)。

- 输出新版本和修改依据，保留原稿
- 按实际风险分离内容、结构、表达、压缩；局部任务不制造无用的四套产物
- 明确授权范围内的结构调整不用重复索取许可

遵守 [授权规则](../policies/authorization.md)。生产者输出新文件；检查者保持原输入只读。统计、引用和图件专项真实性需要对应专家证据，接口校验本身不证明真实性。

## 失败、恢复和交接

缺材料返回 blocked 或 partial，并指出影响哪些产物；不依赖缺口的授权工作继续。结果使用 `changes`、`affected_modules`、`unresolved_items`、`limitations` 和有证据的 `checks` 交接。下游只重做确实依赖变更的产物；完整流程仍要经过当前候选的相关门禁。

## 定向更新与评估

修改本模块规则后增加对应行为样例并提升模块版本。评估样例：`revision-bounded`、`revision-missing-evidence`；仅改字数/标题匹配测试不足以验证改进。具体流程见 [模块维护指南](../module-maintenance.md)。
