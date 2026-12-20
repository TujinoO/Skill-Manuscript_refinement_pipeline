# figures4papers 方法融入与多面板实现

适用：多面板定量图、时序/情景地图、地图与统计图组合、跨年份归因图阵。新建或实质重构时由 [figures 模块](modules/figures.md) 按需加载；小修沿用已核实的设计。此页补充可执行方法，不取代 [小倍图比较规则](scientific-small-multiples.md)、真实数据约束或正式独立审核。

## 来源和使用边界

学习来源：Chen Liu（刘晨）的 [figures4papers](https://github.com/ChenLiu-1996/figures4papers)，2026-11-15 固定版本 [`0ddfbd3fc9892e804a3fa01ae46bd0d32617f2aa`](https://github.com/ChenLiu-1996/figures4papers/tree/0ddfbd3fc9892e804a3fa01ae46bd0d32617f2aa)。已阅读其 SKILL、五份 references 与下表相关项目代码，并查看六张实际导出图的接触表。完整学习清单、哈希、许可、原始快照和取舍记录在本仓库 `audit-output/figures4papers-20261115/`，长期来源绑定见 [来源记录](figures4papers-source.json)。

上游采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)；引用或改编其材料需保留作者、来源、许可及修改说明，非商业条款继续适用。这里用本地文字归纳设计方法，并以 Matplotlib API 自行实现组图工具；没有把上游研究数据混入示例，也不把其许可改写为本仓库许可。以后直接引入上游代码或素材时，单独保留其归属和许可。

上游 `api.md` 是待实现接口约定，`tutorials.md` 明确未提供通用 Python helper 模块，不能假称已有可导入的 `apply_publication_style`。其原生范围主要是 Matplotlib 定量图，**地图制图和 SHAP 专项方法是结合用户四张参考图新增的本地方法**，不能归因于上游已有 GIS/SHAP 支持。用户附件只作为设计来源，图中的数值、空间结果和模型解释均未经本任务科学核验。

## 值得保留的方法，以及如何改成当前模块可用的能力

| 已查看的来源 | 核心方法 | 本地落点与适用调整 |
|---|---|---|
| `scientific-figure-making/references/api.md`、`design-theory.md` | 样式、绘图、导出分层；统一字体、轴线、颜色和输出 | `scripts/figure_composition.py` 提供样式上下文、面板布局、映射、趋势和导出；字体以实际刊载尺寸的 pt 设置，样式不泄漏到其它图 |
| `figure_ImmunoStruct/plot_bars.py` | 同一组方法跨指标对齐，独立图例轴，实际提供的 std 误差条 | 预留共享图例区；类别身份和次序稳定；不同指标保留独立单位；没有重复观测/合法区间时不画误差带 |
| `figure_Brainteaser/plot_brute_force.py` | GridSpec 组织规则图阵，颜色表示方法、纹理表示子类，图例分工 | 嵌套 GridSpec 把数据区、颜色图例、符号图例分开；需要灰度区分时试用线型、标记和纹理并查看实际输出 |
| `figure_MACL/plot_exp_qa.py` | 统一方法样式、参考线、跨面板图例、数据驱动刻度 | 方法→颜色/标记/线型作为一个映射；直接比较同量时固定尺度；独立尺度只能用于明确标注的不同任务 |
| `figure_MACL/plot_overview.py` | 个体轨迹与汇总曲线分层，注释说明参与汇总的 cohort | 淡线只表示真实个体，粗线表示明确定义的统计量；各时间点有效 n 不同须说明，不能把轨迹散布称为 CI |
| `figure_ophthal_review/plot_trend.py` | 趋势与事件注释、图例不压数据 | 日期使用真实时间间距；事件绑定数据源；同日多事件用记录列表，避免字典相同日期键覆盖；事件相邻不推断因果 |
| `figure_RNAGenScape/plot_sweep.py`、`figure_VIGIL/plot_posttraining.py` | 简洁线图、参考线、精确图例、指标方向 | 保留数值 x 间距和真实基准；不将不规则时间/剂量等距排布；箭头方向只在指标定义明确时加入 |

不直接照搬：

- **超宽英寸画布、大字号与粗轴线。** 上游的 28–52 英寸或 24–36 pt 适用于其原始制作尺度，不是论文排版尺寸。先定目标毫米尺寸，再选字号、行列、间距与线宽；缩图和提高 DPI 不能弥补不可读。
- **逐图收紧柱状图纵轴。** 柱高表达从零起算的量时默认保留零基线；窄范围差异可换点区间图或明确标注的局部细节图。比较图阵不默认每格自动缩放。
- **用阴影美化趋势。** `plot_trend` 只绘制输入的真实序列；区间必须显式提供上下界和统计含义。累计量填色、样本轨迹和不确定性带分开解释。
- **固定“蓝=本方法、红=基线”。** 可学跨图色义稳定，不能覆盖现有矿物类别、连续量或正负变化色义，也不以颜色暗示基线较差。
- **删光 x 标签。** 只有图例和顺序能完整恢复类别映射时才简化；长方法名可用横向点图或短名配全称映射。
- **默认 tight crop / LaTeX / 全部格式。** 固定毫米导出默认不裁画布；Matplotlib mathtext 满足时不加 TeX 依赖。按交付选择 PNG/PDF/SVG/TIFF，不强制 EPS。

## 四类用户参考图怎样转成设计方案

### 1. 年份地图图阵（用户图1）

16 年是一个年份因素的 4×4 换行序列，不能称为两个实验因素。每年地图使用相同数据支持、投影、范围、长宽比、边界版本与处理；固定分级阈值/类别颜色，底部共享分级色条。年份和面板号短且对齐。缺测与零值分开，缺测可用单独色块图例；开放上界应使用明确 `extend`/标签，不能将 ≥60 偷换成最大值60。

真实地图需记录 `data_crs`、`display_crs`、extent、栅格仿射/像元大小、边界源与版本、时间/单位、缺测规则。网格不一致先按研究方法对齐，不能为图好看自动重采样改变分类。类别栅格避免平滑插值；连续数据使用什么重采样须记录。所有图共用同一 Normalize/BoundaryNorm 对象，不能只复用 cmap 名称。

指北针表示的方向与投影对应；比例尺依据投影/测地距离计算，不能直接在经纬度坐标中画“1000 km”。插图使用真实边界、独立 extent、合适的投影及与主图一致的样式；插图面积和位置保持一致，不掩盖有效数据。边界、比例尺、指北针不是从截图裁贴的装饰。Cartopy、GeoPandas、Rasterio 或现有 GIS 流程按环境选择，不在组图工具里悄悄联网下载底图。

### 2. 地图＋时间趋势综合图（用户图2）

地图回答“在哪里”，曲线回答“何时、多大、影响多少”。通过真实变量、年份、空间支持和聚合定义连接，不能只拼四张不相关小图。用嵌套 GridSpec 把地图和其水平色条视为一个块，再与三个统计图对齐；共享语义不代表不同量共用一个纵轴。

跨多个数量级且全部为正的密度可用 LogNorm，色条刻度和图注说明对数映射；0 有自己的语义，不能与负值一起默默屏蔽。若采用 `log1p` 等变换，记录公式、单位和刻度逆变换。总量、人口加权均值与超阈值比例各写清公式/分母、有效区间和缺测处理；确认使用同年有效人口或指定权重。面积/人口加权不能用简单像元均值替代。x 轴使用真实年份和间隔，缺年断线，不通过跳过缺年把线连成连续观测。

### 3. 情景×年份，年度值＋增量（用户图3）

按年份为行，列按“情景A年度值、情景B年度值、情景A增量、情景B增量”分成两块；标题明确因素。年度值为同一套顺序色图与固定范围，增量为以物理零点为中心的发散色图和另一套固定范围。每块一个色条，不能把绝对量与差值合成一根色条。

在 Figure Contract 写清基准期、基准统计量、逐像元差值/百分比变化公式、单位及范围。不同像元支持或缺测交集先处理；百分比变化的分母为零时单独标记。零增量与缺测必须可区分。正负范围可以对称以支持比较；若不对称，用 TwoSlopeNorm 锁定0及端点并说明。不能把一张历史地图逐次加深颜色假造未来情景。

### 4. 跨年份 SHAP/归因图阵（用户图4）

同一面板的两种量分开：下轴为带正负号的贡献分布，上轴为 `mean(abs(phi))` 的重要性，淡灰横条置于点云下层。两个轴独立标明单位和量，不把条长按下轴解释。共用零线、贡献轴范围、顶部重要性范围和特征→显示名映射。若分布过密，对真实点做可说明的抽样/栅格化；抽样不改变用于计算重要性的完整样本集合。

比较特征随年份的变化时，默认按有依据的合并重要性或学科次序固定行序；若任务专门比较年度排名，可逐年排序，但每格显示准确特征名并声明行位变化。不能在标题写一个因素、点云却取另一列。排序后的贡献、原始特征值、标签和条形均使用同一索引。

共享颜色条表示特征值高低，必须说明跨特征/年份归一化政策。原始物理单位不可直接混成一个统一数值色标；可用固定参考分位数或声明的逐特征归一化，保留 clipping/常数列/缺测规则。年内各自标准化只能解释年内相对高低，不保证同色对应跨年同一物理值。不能把 mean|SHAP|、贡献正负和特征值颜色混为同一种量。

绑定模型版本、解释器、背景/参考数据、评估样本、目标类别/输出、输出空间（raw/logit/probability等）、特征工程与样本量。不同输出空间的贡献不能直接共轴比较。归因表示模型关联，不能由图推断因果。缺少真实解释结果时仅提供标明演示用途的版式，不能由重要性反推捏造点云。

## 本地可运行工具

依赖：当前选定 Python 环境的 Matplotlib、NumPy；本地自测另用 Pillow 检查实际 PNG 尺寸。导入不改变全局样式、不选后端、不产生文件。批处理脚本在导入 pyplot 前选择 Agg。

| 函数 | 用途与关键约束 |
|---|---|
| `publication_style(FigureStyle(...))` | 用 with 管理局部 rcParams；字号为实际最终尺寸 pt；中英文指定已安装字体并检查缺字警告；正式导出也置于此上下文 |
| `create_panel_grid(..., width_mm, height_mm, footer_rows=...)` | 返回 figure、二维 axes、页脚嵌套 GridSpec；用 `footers[0][0, :]` 给图例/色条预留空间，GeoAxes按同一 GridSpec 原理另建 |
| `panel_label(ax, index, title)` | 在标题位置稳定生成 a..z、aa.. 标记；顶轴/长标题需另检查间距 |
| `shared_mappable(...)` | 显式线性/分级/对数/零点发散映射；不自动从各格求范围；返回对象的 norm/cmap 在同块复用 |
| `validate_color_data(values, mapping)` | 保留掩膜、屏蔽 NaN/inf；检查固定范围溢出与 log 非正值；all-missing格另加“缺测”标记 |
| `add_shared_colorbar(fig, slot, mapping, label=...)` | 使用同一映射与 extend 策略，色条单位和适用面板明确 |
| `add_shared_legend(fig, slot, axes)` | 从全部轴汇总并去重，后面板独有系列也保留；同名不同色/线型/标记拒绝静默合并；自定义复合句柄由调用方显式建图例 |
| `plot_trend(..., interval=(low, high), interval_label=...)` | 不自动生成阴影；有明确意义的区间才绘带；NaN断线，上下界与点估计对齐 |
| `export_figure(..., sources=[...], metadata={...})` | 按原毫米尺寸输出新版本 PNG/PDF/SVG/TIFF，记录输入/输出哈希、依赖、轴窗尺寸、最小字号、越界和渲染警告；不覆盖同名文件 |

```python
import matplotlib
matplotlib.use("Agg")
from figure_composition import publication_style, create_panel_grid, panel_label, export_figure

# 将 <skill_root>/scripts 加入项目导入路径；数据、标签和尺度来自真实契约。
with publication_style():
    fig, axes, footer = create_panel_grid(2, 2, width_mm=180, height_mm=135)
    # 在 axes[row, col] 上接入真实数据；按任务确定真实尺寸，180 mm仅为语法示例。
    panel_label(axes[0, 0], 0, "Actual condition")
    # export_figure(fig, project_output / "figure_new_version", sources=[actual_data_path])
```

不要 `from figures4papers import ...`；本地工具是以上脚本，不依赖上游安装。Python/R/MATLAB 仍由 [绘图库工作流](plot-library-workflow.md) 选择，不能将这个 Python helper 变成所有任务的强制引擎。

四类可运行演示和回归命令：

```powershell
python -B -X utf8 scripts/figure_composition_demo.py --output <new-output-directory> --width-mm 240
python -B -X utf8 scripts/figure_composition_self_test.py
```

演示仅含**合成数据**，标题和 JSON 均标识用途；输出 NPZ 保存全部数据，脚本/数据哈希绑定于每个 export JSON。示例中的场图无 CRS，不是中国地图，不画虚构国界/指北针/比例尺；归因示例用确定性点抖动，不假称 SHAP beeswarm 算法或拟合模型。240 mm是可调演示尺寸，不是出版规范。真实任务替换真实数据后重做尺度、物理尺寸和检查。

## 交接与验收

在现有 Figure Contract / build manifest 的 panel_map、small_multiples、style_references 中补充：源字段与过滤规则、样本/时间次序、颜色与轴范围、缺失及溢出策略、基准/公式、图例对应区域、毫米尺寸、选用函数和实际依赖版本。地图加投影/边界，归因加模型/解释器信息。无需新增公共请求 schema 或全稿审批。

先检查导出整图，再按真实尺寸检查最密面板、地图插图、上下轴、中文/负号、图例和色条；比较修订前后使用相同材料、尺寸与尺度。选择一个布局引擎：constrained layout 或手工 GridSpec 调整，避免反复叠加 tight_layout；定稿检查后不再修改对象而沿用旧证据。

export JSON 仅是辅助诊断：越界0不能证明没有遮挡，缺字警告0不能证明字体正确，SVG保留文本不保证所有对象可编辑，PDF/SVG中的地图/点云可能仍是栅格。读取实际文件才能评价视觉质量。自检不能冒充独立白盒/黑盒图件审核；正式验收仍按已有模块执行。四个合成示例通过也不能证明未来论文图或制图精度已达标。
