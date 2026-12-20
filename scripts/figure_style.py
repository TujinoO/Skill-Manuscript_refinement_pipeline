#!/usr/bin/env python3
"""Read local figure palettes and export a data-free SVG style preview. Standard library only."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PALETTES = ROOT / "references/figure-palettes.json"


def rgb(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Expected opaque #RRGGBB color")
    return tuple(int(value[i:i+2], 16) / 255 for i in (1, 3, 5))


def luminance(value):
    vals = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb(value)]
    return sum(a * b for a, b in zip(vals, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def read_palettes(path=PALETTES):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0":
        raise ValueError("Unsupported palette schema")
    seen = set()
    for value in data["base"].values():
        rgb(value)
    for p in data["palettes"]:
        if p["id"] in seen:
            raise ValueError("Duplicate palette id")
        seen.add(p["id"])
        kind = p["kind"]
        if kind not in {"categorical", "emphasis", "sequential", "diverging"}:
            raise ValueError("Unknown color role")
        colors = p["preview_colors"] if kind in {"sequential", "diverging"} else p["colors"]
        if not colors:
            raise ValueError("Empty palette")
        for value in colors + p.get("fills", []):
            rgb(value)
        if kind in {"categorical", "emphasis"}:
            if len(p.get("fills", [])) != len(colors) or len(p.get("redundant_cues", [])) != len(colors):
                raise ValueError("Each category needs its own fill and noncolor cue")
        else:
            positions = p.get("preview_positions", [])
            if not p.get("colormap") or len(colors) != len(positions) or positions != sorted(set(positions)):
                raise ValueError("Continuous previews need a named colormap and distinct ordered sample positions")
            if positions[0] != 0 or positions[-1] != 1:
                raise ValueError("Preview samples must cover 0..1")
        if kind == "diverging" and not p.get("requires_meaningful_center"):
            raise ValueError("Diverging colors need a meaningful reference")
    return data


def inspect_palette(data, ident):
    selected = [p for p in data["palettes"] if p["id"] == ident]
    if not selected:
        raise ValueError("Unknown palette: " + ident)
    p = selected[0]
    base = data["base"]
    result = {"palette": p, "base": base,
              "text_contrast": [{"background": c, "ratio": round(contrast(base["ink"], c), 3)}
                                for c in [base["canvas"], base["group_fill"], *p.get("fills", [])]],
              "boundary": "Opaque color diagnostics only; not scientific, print, color-vision or rendered-figure approval."}
    if p["kind"] in {"categorical", "emphasis"}:
        result["mark_contrast_on_white"] = [{"color": c, "ratio": round(contrast(c, base["canvas"]), 3)} for c in p["colors"]]
    else:
        result["preview_luminance"] = [round(luminance(c), 5) for c in p["preview_colors"]]
        result["use_full_colormap"] = True
    return result


def preview_svg(data):
    base = data["base"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1740" viewBox="0 0 1800 1740" role="img" aria-labelledby="title desc">',
             '<title id="title">论文图件配色与组织预览</title>',
             '<desc id="desc">配色与版式教学示意，不含研究数据。前四套为本地色板，后两套为连续色图采样。</desc>',
             '<rect width="1800" height="1740" fill="white"/>',
             '<g font-family="Microsoft YaHei, Noto Sans CJK SC, Arial, sans-serif">']

    def rect(x, y, w, h, color, stroke=None):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"' +
                     (f' stroke="{stroke}" stroke-width="1"' if stroke else '') + '/>')

    def text(x, y, value, size=22, color=None, weight="400"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color or base["ink"]}">{escape(value)}</text>')

    text(65, 60, "FIGURE DESIGN / 2.2", 18, base["secondary_ink"], "600")
    text(65, 122, "颜色分工明确，画面主次清楚", 42, weight="600")
    text(65, 165, "配色与版式示意 · 不含研究数据 · 非 Nature 官方色板", 23, base["secondary_ink"])
    rect(65, 195, 1670, 2, base["grid"])
    text(65, 236, "常见问题示意：色块面积大、每步同样抢眼", 24, weight="600")
    text(945, 236, "本次默认方向：白底、深字、小面积语义色", 24, weight="600")
    for col, improved in enumerate((False, True)):
        x0 = 65 if col == 0 else 945
        colors = ["#FF3C63", "#00B8DD", "#AF48ED"] if not improved else [base["group_fill"], "#EDF2F6", "#F6EFE7"]
        for i, label in enumerate(("输入对象", "处理过程", "证据输出")):
            x = x0 + i * 255
            rect(x, 264, 220, 120, colors[i], base["grid"] if improved else None)
            if improved:
                rect(x, 264, 220, 5, [base["line"], "#446B8E", "#A86F3D"][i])
            text(x+28, 329, label, 24)
            if i < 2:
                text(x+229, 329, "→", 23)
    text(65, 429, "先修正无语义的着色，再调整色相；实际任务的数据、比较关系和范围保持可追溯。", 24)
    text(65, 476, "四套离散方案  /  深色画点线，浅色只做分组；类别须配标签、位置或线型", 25, weight="600")

    summaries = {
        "blue_ochre": "两方法 / 观测与预测 · 按稳定名称绑定颜色",
        "teal_clay": "两类别 / 机制分支 · 不预设好坏或正负",
        "mineral_four": "最多四个模态或类别 · 补充形状和线型",
        "neutral_focus": "上下文 / 参考 / 重点 · 参考仍需清晰可辨",
        "sequential_cividis": "单向强度、概率、误差 · 使用完整 cividis",
        "diverging_brbg": "有意义参照两侧的差异 · 使用完整 BrBG"
    }
    for i, p in enumerate(data["palettes"]):
        x = 65 + (i % 2) * 880
        y = 515 + (i // 2) * 295
        text(x, y, p["name"], 29, weight="600")
        text(x, y+38, summaries[p["id"]], 21, base["secondary_ink"])
        quantitative = p["kind"] in {"sequential", "diverging"}
        colors = p["preview_colors"] if quantitative else p["colors"]
        gap = 4 if quantitative else 18
        width = (785 - gap * (len(colors)-1)) / len(colors)
        for j, color in enumerate(colors):
            px = x + j * (width+gap)
            rect(px, y+62, width, 57, color)
            if not quantitative:
                rect(px, y+123, width, 32, p["fills"][j])
            text(px+3, y+(180 if not quantitative else 151), color, 17)
        note = "采样色块仅用于预览；实际数据范围、中心与缺测需另行定义。" if quantitative else "色块可比不等于色觉无障碍；须检查最终渲染和非颜色提示。"
        text(x, y+224, note, 19, base["secondary_ink"])
        rect(x, y+248, 785, 1, base["grid"])
    rect(65, 1402, 1670, 1, base["grid"])
    text(65, 1450, "图型 → 结构 → 色义 → 配图 → 最终尺寸检查", 30, weight="600")
    text(65, 1497, "测井：共享深度轴    影像：同样本同裁切    框架：主路径与局部模块    差异图：有意义的色标中心", 24)
    text(65, 1541, "自然影像保持真实显示；连续数值使用科学色图；小目标可保留醒目颜色。", 24)
    text(65, 1602, "不要整体降饱和度。不要把浅色用于小字。不要让不同面板的同一种颜色代表不同对象。", 23)
    text(65, 1660, "色值来源：references/figure-palettes.json  ·  规则：references/figure-design-style.md", 21, base["secondary_ink"])
    parts.append('</g></svg>')
    return '\n'.join(parts)


def write_preview(data, path):
    target = Path(path)
    if target.suffix.lower() != '.svg':
        raise ValueError("Preview output must have .svg extension")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('x', encoding='utf-8') as stream:
        stream.write(preview_svg(data))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', choices=['list', 'inspect', 'preview'])
    ap.add_argument('--palette')
    ap.add_argument('--output')
    args = ap.parse_args()
    try:
        data = read_palettes()
        if args.command == 'list':
            out = [{k: p[k] for k in ('id', 'name', 'kind', 'use_for')} for p in data['palettes']]
        elif args.command == 'inspect':
            if not args.palette:
                raise ValueError('inspect requires --palette')
            out = inspect_palette(data, args.palette)
        else:
            if not args.output:
                raise ValueError('preview requires a new --output SVG path')
            write_preview(data, args.output)
            out = {'preview': str(Path(args.output).resolve()), 'research_data': False}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'error': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
