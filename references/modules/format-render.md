# format-render — 格式转换、编译、排版和实际页面验证

接口版本：1.0.0。结构字段以 [module-registry.json](../module-registry.json) 为唯一维护来源；公共请求/结果格式见 [module-interface.md](../module-interface.md)。本页负责语义执行约定。

## 职责边界

本模块负责格式转换、编译、排版和实际页面验证。流程阶段是调用位置，不是本模块自行开启的另一套流水线。只处理当前请求提供的范围，未知来源明确列出。

输入角色：source_artifact, delivery_format, verified_layout_constraints。完整性由当前操作决定：plan/status 可以仅用请求与已有材料；生产或审查至少需要冻结的实际文件。可选补充上下文不应变成无条件阻断项。

可生成的产物种类、候选生产/检查技能和受影响模块均查询注册表，不在其他提示词复制一套清单。候选技能按子任务选择，不要求全部调用。

## 执行与验收

- 源结构、渲染结果和实际逐页检查分别报告
- 转换稿锚点能对应原稿；PDF 文本不证明源格式无问题
- 最终检查发现需改文稿时回生产阶段，生成新候选后复查

遵守 [授权规则](../policies/authorization.md)。生产者输出新文件；检查者保持原输入只读。统计、引用和图件专项真实性需要对应专家证据，接口校验本身不证明真实性。

## 失败、恢复和交接

缺材料返回 blocked 或 partial，并指出影响哪些产物；不依赖缺口的授权工作继续。结果使用 `changes`、`affected_modules`、`unresolved_items`、`limitations` 和有证据的 `checks` 交接。下游只重做确实依赖变更的产物；完整流程仍要经过当前候选的相关门禁。

## 定向更新与评估

修改本模块规则后增加对应行为样例并提升模块版本。评估样例：`format-render-bounded`、`format-render-missing-evidence`；仅改字数/标题匹配测试不足以验证改进。具体流程见 [模块维护指南](../module-maintenance.md)。
