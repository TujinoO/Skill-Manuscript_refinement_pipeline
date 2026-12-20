# 科研绘图库与代码示例的使用

本规则适用于本 skill 的每次图件制作和修改。把论文图例、绘图库实现与本研究数据连接起来，工作量随任务调整。质量以科学表达和最终画面评价，使用语言的数量不计分。

## 每次怎样执行

1. **明确改善目标。** 说明读者要比较什么，核对数据结构、统计单位、既有脚本、用户指定语言和输出要求。以现有图作为修订基线；新图先形成可比较的初稿。
2. **检索实现。** 新图、实质重构或新图型：先用 [素材库深度迁移](figure-reference-transfer.md) 确定值得比较的数据表达、配色角色和组合方式，再找能实现它的官方图库、包文档和代码模板。论文图例回答“怎样表达”，代码示例回答“怎样实现”；不能因现成柱状图最方便就提前锁定图型。实际打开所选示例的代码与效果图，核对输入结构、统计含义和版本。评估Python、R、MATLAB后深入最相关生态，不要求三种语言各运行一遍。已认可图的小修复核已用示例与API，原方案不足时再扩展检索。
3. **选择工具。** 遵循用户明确指定的语言、现有项目代码及已保存偏好；无偏好且用户授权选型时，依据所需表达、环境和交付格式选择。记录所选库、示例和理由。跨语言示例可以启发构图，实际代码、预览和导出使用已选引擎。
4. **适配真实数据。** 先理解示例的数据映射、聚合、排序、归一化和统计计算，再替换数据。移除演示数据和虚构区间；核对样本数、配对 ID、单位、缺测、失败案例、误差定义和坐标范围。复杂模板先做最小可运行验证，随后接入完整真实数据。
5. **对照并改进。** 在相同数据、统计定义、最终尺寸和可比尺度下对照初稿或上一版本。检查比较是否直接、主次是否清楚、图例与色标是否易读、有效信息是否增加。修复后检查最新导出；不能通过截轴、改变分母、隐藏失败或改变图像处理制造“改进”。正式候选继续执行独立图件审核。
6. **保存可复用实现。** 交付实际使用的脚本、依赖版本、输入映射、参考记录及最终输出。简述采用的示例和可观察改进；未运行、未查看或未验证的部分明确标记。没有同材料对照时，只报告完成的规则或检查，不声称已经证明质量提升。

记录放进已有 `reference_selection`、Figure Contract 或生成记录，避免重复文档。参考代码属于实现来源，不能列作研究数据。

## 按任务查找参考

多面板实现可直接使用 [figures4papers 方法融入](figures4papers-integration.md) 的已查看来源索引和本地 `scripts/figure_composition.py`。先判断其布局与当前数据的适配性，再复用预留图例区、统一映射和毫米尺寸导出；四类合成演示用于实现验证，不能作为研究数据。该参考不新增强制外部技能/引擎依赖，也不要求每次重新下载上游项目。

优先使用官方示例和项目中已验证的实现。以下是检索入口，实际绘图须定位具体示例；首页可访问不等于代码已检查或已运行。API 以实际安装版本为准。

| 任务 | Python 入口 | R 入口 | MATLAB 入口 |
|---|---|---|---|
| 精确坐标、区间、散点和曲线 | [Matplotlib Gallery](https://matplotlib.org/stable/gallery/index.html)；nature-figure 的 `references/template-catalog.md` | [ggplot2 reference/examples](https://ggplot2.tidyverse.org/reference/) | [Types of MATLAB Plots](https://www.mathworks.com/help/matlab/creating_plots/types-of-matlab-plots.html) |
| 分布、分组与配对比较 | [Seaborn examples](https://seaborn.pydata.org/examples/index.html)；配对模板 | ggplot2 的 point、line、errorbar、boxplot 示例；先确定统计层级 | 官方 scatter、errorbar、boxchart 示例；核对版本和工具箱 |
| 多面板、共享坐标、图例与嵌图 | Matplotlib 的 subplot mosaic、GridSpec、inset 示例 | [patchwork layout guide](https://patchwork.data-imaginist.com/articles/guides/layout.html) | [tiledlayout examples](https://www.mathworks.com/help/matlab/ref/tiledlayout.html) |
| 同型小倍图、条件×样本图阵 | [Seaborn FacetGrid](https://seaborn.pydata.org/generated/seaborn.FacetGrid.html)、relplot/catplot；Matplotlib subplots的sharex/sharey和嵌套GridSpec | [facet_grid](https://ggplot2.tidyverse.org/reference/facet_grid.html)、facet_wrap；明确levels、drop与scales，再用patchwork组合图块 | tiledlayout/nexttile按固定因子表循环；显式统一xlim/ylim/clim并安排共用图例/色条 |
| 地图、地理坐标、栅格和剖面 | [Cartopy gallery](https://cartopy.readthedocs.io/stable/gallery/index.html)；Matplotlib 图像/剖面示例 | [sf](https://r-spatial.github.io/sf/)；[terra](https://rspatial.github.io/terra/reference/index.html) 的绘图示例 | Mapping Toolbox 官方示例（有许可时）；普通深度剖面可用基础坐标轴 |
| 热图、注释矩阵与层次分组 | Matplotlib annotated heatmap；Seaborn heatmap/clustermap | [ComplexHeatmap book](https://jokergoo.github.io/ComplexHeatmap-reference/book/) | 官方 heatmap、imagesc、colorbar 示例 |
| 仿真、光谱、信号与三维场 | Matplotlib contour、surface、spectral 类示例 | ggplot2 contour/tile/line 示例及实际所需领域包 | 对应输出的官方 plot、contour、surf 示例；[exportgraphics](https://www.mathworks.com/help/matlab/ref/exportgraphics.html) 导出 |

深度轨道、光谱、矿物分类、配准影像对比等地学任务，优先借用共享轴、同位放大、分类色义、比例尺和不确定性表达的实现，不照搬无关领域的结构。

社区图库、GitHub 和 [MATLAB File Exchange](https://www.mathworks.com/matlabcentral/fileexchange/) 可补充官方示例。复用前查看原作者来源、许可、版本、依赖、示例输入输出及实际代码，不凭截图或下载量判断科学适用性。执行前检查文件写入、网络访问和外部命令，不直接运行远程安装脚本。不上传研究数据来试用在线示例。

## 制作工具与技能衔接

- **Python / R：** 使用 `nature-figure` 当前选型、模板适配和导出约定。Python 读取其 `static/fragments/backend/python.md`，复用模板时读取 `references/template-catalog.md` 与 `references/asset-adaptation.md`；R 读取 `static/fragments/backend/r.md`、`references/r-workflow.md` 及适用的模板适配说明。只加载本次相关材料。
- **MATLAB：** 用依赖解析器定位当前 `matlab` skill，读取绘图相关说明；以本页和图件模块补齐科研图件契约、来源与独立审核。使用真实 `.m` 脚本及 MATLAB 导出，不将其冒充 nature-figure 的第三个引擎。全稿 L7 注册 `matlab` 为 producer，保留真实 skill 路径/哈希、Figure Contract、build manifest、export 及独立 QA；它没有 reviewer/gate 权限。
- **逻辑图与组装：** 使用 `research-figure-design`。只为需要定量或空间表达的面板调用适合的绘图库；纯逻辑图可记录三种数值工具均不适用，改查原生对象/布局示例。PPTX 中的文字、连接和结构保持原生可编辑，定量图可作为独立可替换的冻结输出。
- **工具缺失：** 核实所选引擎、库及版本，未运行脚本按未验证交付，不用另一种语言画替代图后冒充原引擎结果。继续完成数据映射、代码和其它独立工作；切换工具遵循用户偏好与实际授权。Octave 兼容性单独检查，不默认等价于 MATLAB 渲染。
- **参考不可访问：** 使用可核验的本地缓存、已有示例或已安装库文档，记录实际来源和访问限制。不编造链接、查看过程或执行结果；单个外部图库不可用不阻断仍可完成的绘图。

## 最少参考与检查记录

在已有交接记录中写清以下内容，不改变公共请求/结果 schema：

- **选型：** 实际引擎、包及版本、选择理由；其它生态是否有更适合的表达可借鉴。
- **示例：** 具体 URL 或本地路径、标题/定位、查看日期；代码和效果图各自是否实际查看；使用的本地代码保存哈希或可恢复版本。
- **适配：** 采用的布局/API/编码、目标面板、输入列到视觉元素的映射、统计和数据处理变化、许可/署名要求。
- **验证：** 区分已检索、已阅读、已适配、已运行、已检查最终渲染；示例跑通不等于真实数据图通过。
- **改进：** 基线与当前导出路径、相同数据及最终尺寸的核对、解决的具体问题、未解决的问题。已认可图的局部修改检查受影响部分及整体是否退化，不强行重新设计。

审核者同时检查参考适用性与最终画面。使用知名库、更多包、复杂模板或高分辨率，均不自动增加质量评分。

小倍图实现读取[逐格映射与最终尺寸规则](scientific-small-multiples.md)。由数据表生成面板，锁定因子次序和颜色身份，检查绘图库是否丢弃空水平或对每格自动缩放。实际比较需要保留的失败/缺测单元不能因facet默认行为消失；独立尺度必须显式说明。页面饱满依靠共享标注和紧凑对齐，不依靠缩小必要字号。
