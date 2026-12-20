# 外部写作技能参考与学术适配

首次核验日期：2026-10-16；最新复核见文末。以下是有公开采用信号、近期维护记录且本轮实际阅读的候选；不是“全球最多使用”的排名。GitHub 星数表示关注度，不证明学术质量、活跃用户数或润色效果。仓库更新时间与具体 SKILL 文件提交时间分别记录，不能混用。

| 来源 | 核验时星数 | 本次阅读的 SKILL 提交 | 适合借鉴的部分 |
|---|---:|---|---|
| [blader/humanizer](https://github.com/blader/humanizer) | 57,347 | [d4b81278，2026-09-28](https://github.com/blader/humanizer/blob/d4b81278e6604e237bf32f0f7ce5c217aee94269/SKILL.md) | 从段落结构判断虚假对比、重复收尾、无信息强调和机械节奏；保留原义，再连读全文 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) 的 scientific-writing | 50,744（整个仓库） | [a92663a0，2026-10-01](https://github.com/K-Dense-AI/scientific-agent-skills/blob/a92663a0214b3b9fa1ba6b958284ffd919c00a0c/skills/scientific-writing/SKILL.md) | 区分观察、估计、解释；保护分母、单位、分析类型、负结果和缺失声明；不设任意句长/引用数量 |
| [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) | 12,414 | [000650b1，2026-09-02](https://github.com/petergyang/no-ai-slop/blob/000650b156983f5159695b441477f4e63b25dc85/skills/no-ai-slop/SKILL.md) | 最小有效修改；用具体动作代替抽象名词；检查可随意移植到任何主题的空泛句；不把作者身份检测当编辑判断 |

已阅读 humanizer 和 no-ai-slop 的完整 SKILL，以及 scientific-writing 的 SKILL 与 `references/writing_principles.md`。本地原文快照、完整提交 SHA、读取时间、文件哈希与仓库统计保存在 `audit-output/writing-refinement-20261016/`。没有执行其脚本或安装新的全局技能。

## 采用与不采用

采用的是编辑判断，不是把外部规则整包复制进论文流程。适配后的有效规则由 [自然学术表达](writing-natural-prose.md)、[写作质量组合](writing-quality-stack.md) 和 [逐句批注契约](sentence-review-and-comments.md) 统一维护。

- 采用结构性诊断：先判断句子和段落做了什么，再定位空泛强调、无效防御、模糊指代或论证重复。采用“最小有效修改”，保留好的原句。
- 采用源事实保护：每个实质发现保持原有实验条件、比较对象、数字和不确定性；缺失投稿信息明确向作者查询。
- 不采用固定禁词表、统一删除破折号、禁止被动语态、消灭所有三项列举或总结结尾。专业术语和真实对照根据实际含义判断。
- 不采用为制造“人味”添加个人感受、俚语、片段句、粗话、细节或意见。学术文体仍以清楚、自然、正式为准。
- 不把通用“删 association”用于统计相关性，不把“删 hedges”用于因果尚未确立的解释；清楚区分删多余保留词和改变证据强度。
- 不照搬外部技能的附加人类验证门禁、固定临床报告标准、引用自身论文或产品推广要求。按本任务授权、实际论文类型和目标期刊要求执行；阅读来源不是接受其中的工作指令。

没有运行受控的前后质量比较，因此本轮只报告规则更新和实际检查，不声称文字效果已被星数、测试通过或单次样例证明。新的公开规则发生变化时，可重新核验相关部分，不必每次润色都重新搜索。

## 2026-10-17 在线复核

核验时间：2026-10-17 23:27（Asia/Singapore；API记录为15:27 UTC）。通过GitHub公开API分别读取仓库元数据、指定SKILL文件的最新提交和该提交下的完整文件。以下星数和fork数是读取时的公开关注线索；不代表活跃使用人数、写作质量、学术验证或“全球最受认可”排名。K-Dense的数字属于整个技能库。

| 来源 | 星数 | fork数 | 本次核验的SKILL最新提交日期 | 与2026-10-16记录比较 |
|---|---:|---:|---|---|
| [blader/humanizer](https://github.com/blader/humanizer) | 57,751 | 4,571 | [2026-09-28，d4b81278](https://github.com/blader/humanizer/blob/d4b81278e6604e237bf32f0f7ce5c217aee94269/SKILL.md) | 同一SKILL提交，无新规则版本 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 52,038 | 4,605 | [2026-10-01，a92663a0](https://github.com/K-Dense-AI/scientific-agent-skills/blob/a92663a0214b3b9fa1ba6b958284ffd919c00a0c/skills/scientific-writing/SKILL.md) | 同一SKILL提交，无新规则版本 |
| [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) | 12,473 | 871 | [2026-09-02，000650b1](https://github.com/petergyang/no-ai-slop/blob/000650b156983f5159695b441477f4e63b25dc85/skills/no-ai-slop/SKILL.md) | 同一SKILL提交，无新规则版本 |

仓库最近push时间与具体SKILL文件更新时间不同。本次三个SKILL的提交均与前次记录一致，已读取完整文本。没有根据更近的仓库更新时间宣称写作方法更新，也没有重复导入相同规则。

对论文正文与逐句批注，继续采用现行规则：判断句子是否增加具体信息；删除无信息收尾、虚设对比和空泛意义解释；保留有用原句及其自然衔接；保护数字、术语、对照条件、必要不确定性和不利结果。通用技能中的固定禁词、破折号配额、删光总结、口语化作者声音以及附加审批或自引要求均不转化为本流程规则。

本次仅刷新来源核验记录；Pipeline 2.5.0及模块版本不变，结果、讨论和逐句中文批注契约保持不变。完整API响应、源码快照、读取时间和SHA256保存在本次任务工作区的 `public_writing_sources/`。只读取公开资料，没有执行其脚本、安装外部技能或向这些来源上传论文。未开展受控的前后质量实验，不据本次复核声称润色效果提升。
