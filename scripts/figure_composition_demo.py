#!/usr/bin/env python3
"""Four runnable composition studies, exclusively SYNTHETIC demonstration data.

Run: python -B -X utf8 scripts/figure_composition_demo.py --output <new-directory>
These are layout examples, not maps of China or model explanation results.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

from figure_composition import (FigureStyle, publication_style, create_panel_grid,
    panel_label, shared_mappable, validate_color_data, add_shared_colorbar,
    add_shared_legend, plot_trend, export_figure)


def fields():
    y, x = np.mgrid[-1:1:55j, -1.4:1.4:80j]
    mask = ((x / 1.3) ** 2 + y ** 2 > 1) | ((x < -1) & (y > .4))
    base = 18 + 35 * np.exp(-((x + .6) ** 2 / .25 + (y - .35) ** 2 / .12))
    base += 25 * np.exp(-((x - .7) ** 2 / .12 + (y + .25) ** 2 / .35))
    stack = np.array([base + 9 * np.sin(x * 3 + i / 3) * np.cos(y * 4) + i * .7
                      for i in range(16)])
    stack[:, mask] = np.nan
    return stack


def show_field(ax, data, mapping):
    # This is an abstract field without CRS; no decorative geographic claims.
    values = validate_color_data(data, mapping)
    ax.imshow(values, cmap=mapping.cmap, norm=mapping.norm, origin="lower",
              interpolation="nearest", extent=(-1.4, 1.4, -1, 1))
    ax.set_axis_off()


def finish(fig, output, name, data_path, **metadata):
    fig.suptitle("SYNTHETIC DEMO ONLY — " + metadata.pop("title"), fontsize=9, weight="bold")
    payload = export_figure(fig, output / name, dpi=220,
        sources=[data_path, Path(__file__), Path(__file__).with_name("figure_composition.py")],
        metadata={"evidence_type": "synthetic_layout_demonstration", **metadata})
    plt.close(fig)
    return payload


def demo_sequence(output, data, data_path, width):
    fig, axes, foot = create_panel_grid(4, 4, width_mm=width, height_mm=width*.83,
                                      footer_rows=1, footer_ratio=.6)
    mapping = shared_mappable(boundaries=[0, 20, 40, 60, 80],
        cmap=ListedColormap(["#D1E2EE", "#FFF1BF", "#F6B779", "#B64342"]))
    for i, ax in enumerate(axes.flat):
        show_field(ax, data[i], mapping)
        panel_label(ax, i, str(2010 + i))
    add_shared_colorbar(fig, foot[0][0,:3], mapping, label="Synthetic annual index / arbitrary units",
                        ticks=[0, 20, 40, 60, 80])
    lax = fig.add_subplot(foot[0][0,3]); lax.set_axis_off()
    lax.legend(handles=[Patch(facecolor="#E1E3E5", label="Missing")], loc="center")
    return finish(fig, output, "01_wrapped_fields", data_path,
        title="16 ordered fields", mode="wrapped_single_factor", order=list(range(2010, 2026)))


def demo_scenarios(output, data, data_path, width):
    fig, axes, foot = create_panel_grid(4, 4, width_mm=width, height_mm=width*.86,
                                      footer_rows=1, footer_ratio=.6)
    annual = shared_mappable(vmin=0, vmax=100, cmap="YlOrRd")
    delta = shared_mappable(vmin=-30, vmax=30, center=0, cmap="RdBu_r", extend="both")
    for row in range(4):
        for col in range(4):
            scenario = col % 2
            value = data[row*4+scenario] + 3*row*(scenario+1)
            is_delta = col >= 2
            show_field(axes[row,col], value-data[0] if is_delta else value,
                       delta if is_delta else annual)
            panel_label(axes[row,col], row*4+col,
                        f"{2040+20*row} | S{scenario+1} | {'change' if is_delta else 'level'}")
    add_shared_colorbar(fig, foot[0][0,:2], annual, label="Synthetic level / arbitrary units")
    add_shared_colorbar(fig, foot[0][0,2:], delta, label="Change from synthetic baseline / same units",
                        ticks=[-30, 0, 30])
    return finish(fig, output, "02_scenario_level_change", data_path,
        title="scenario × time, two quantity blocks", mode="nested_blocks",
        column_order=["S1 level", "S2 level", "S1 change", "S2 change"], baseline="data[0]")


def demo_mixed(output, data, data_path, width):
    # Nested GridSpec leaves the map and its colorbar in a single coherent block.
    fig = plt.figure(figsize=(width/25.4, width*.75/25.4), layout="constrained")
    grid = fig.add_gridspec(2,2)
    left = grid[0,0].subgridspec(2,1,height_ratios=[1,.07])
    map_ax = fig.add_subplot(left[0,0])
    mean = np.ma.masked_invalid(data).mean(axis=0)
    mapping = shared_mappable(vmin=10, vmax=70, cmap="YlOrRd")
    show_field(map_ax, mean, mapping); panel_label(map_ax, 0, "Period mean field")
    add_shared_colorbar(fig, left[1,0], mapping, label="Synthetic index / arbitrary units")
    years = np.arange(2010,2026)
    trends = np.ma.masked_invalid(data).mean(axis=(1,2)).filled(np.nan)
    ax = fig.add_subplot(grid[0,1]); panel_label(ax,1,"Domain mean")
    plot_trend(ax, years, trends, label="Domain mean", color="#B64342", marker="o")
    ax.set_ylabel("Synthetic index / arbitrary units")
    ax = fig.add_subplot(grid[1,0]); panel_label(ax,2,"Area above fixed threshold")
    valid = np.isfinite(data)
    fraction = ((data >= 40) & valid).sum(axis=(1,2))/valid.sum(axis=(1,2))*100
    plot_trend(ax, years, fraction, label="Above 40 units", color="#0F4D92", marker="o")
    ax.set_ylabel("Valid grid-cell fraction / %"); ax.set_ylim(0,100)
    ax = fig.add_subplot(grid[1,1]); panel_label(ax,3,"Threshold comparison")
    for threshold, color, marker in [(40,"#B64342","o"),(50,"#AC823D","s")]:
        fraction = ((data >= threshold)&valid).sum(axis=(1,2))/valid.sum(axis=(1,2))*100
        plot_trend(ax,years,fraction,label=f"At least {threshold} units",color=color,marker=marker)
    ax.set_ylabel("Valid grid-cell fraction / %"); ax.set_ylim(0,100); ax.legend()
    for ax in [fig.axes[i] for i in (2,3,4)]:
        ax.set_xticks([2010,2015,2020,2025]); ax.set_xlabel("Year")
    return finish(fig,output,"03_field_and_trends",data_path,
        title="field + complementary trends", statistic="arithmetic mean on identical synthetic grid support",
        denominator="finite grid cells, not population or projected area", uncertainty="none supplied")


def demo_attribution(output, contributions, feature_values, data_path, width):
    fig, axes, foot = create_panel_grid(4,4,width_mm=width,height_mm=width*1.04,
                                       footer_rows=1,footer_ratio=.6)
    # Stable aggregate order supports cross-year comparisons; not per-panel ranks.
    order = np.argsort(-np.mean(np.abs(contributions),axis=(0,1)),kind="stable")
    feature_names = np.array(["Height","Rain","Built area","Solar","Vegetation","Moisture"])
    mapping = shared_mappable(vmin=0,vmax=1,cmap="RdBu_r")
    rng = np.random.default_rng(42)
    for i,ax in enumerate(axes.flat):
        phi = contributions[i,:,order].T
        values = feature_values[i,:,order].T
        importance = np.mean(np.abs(phi),axis=0)
        top = ax.twiny()
        top.barh(np.arange(6),importance,height=.65,color="#DFE5E9",zorder=0)
        top.set_xlim(0,.9); top.set_xticks([0,.4,.8])
        if i < 4: top.set_xlabel("Mean |contribution|",labelpad=2)
        top.set_zorder(0); ax.set_zorder(1); ax.patch.set_visible(False)
        for j in range(6):
            # Deterministic vertical jitter is NOT a density estimator/beeswarm algorithm.
            ax.scatter(phi[:,j],j+rng.uniform(-.20,.20,len(phi)),c=values[:,j],
                       norm=mapping.norm,cmap=mapping.cmap,s=2.5,alpha=.65,
                       edgecolors="none",rasterized=True)
        ax.axvline(0,color="#777777",lw=.55,zorder=0)
        ax.set_xlim(-1.9,1.9); ax.set_xticks([-1,0,1]); ax.set_yticks(range(6),feature_names[order])
        ax.set_ylim(5.6,-.6)
        if i >= 12: ax.set_xlabel("Contribution / a.u.")
        panel_label(ax,i,str(2010+i),y=1.30)
    add_shared_colorbar(fig,foot[0][0,:],mapping,label="Synthetic feature value / common pre-normalized 0–1 scale",
                        ticks=[0,.5,1])
    return finish(fig,output,"04_attribution_array",data_path,
        title="attribution-layout study (not a fitted model)",
        feature_order=feature_names[order].tolist(),order_policy="pooled mean absolute contribution",
        point_layout="deterministic jitter, not SHAP beeswarm", output_units="synthetic",
        feature_color_normalization="synthetic input already 0–1; real features need an explicit policy")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path,help="New directory; existing outputs are never overwritten")
    p.add_argument("--width-mm",type=float,default=240,
                   help="Actual demonstration width, not a journal requirement (default: 240)")
    args=p.parse_args()
    if not np.isfinite(args.width_mm) or args.width_mm <= 0: p.error("positive --width-mm required")
    if args.output.exists(): p.error("Use a new output directory")
    args.output.mkdir(parents=True)
    data=fields()
    rng=np.random.default_rng(20261115)
    features=rng.uniform(0,1,(16,90,6))
    contributions=(features-.5)*np.array([2.6,1.9,1.3,.9,.6,.3])[None,None,:]
    contributions+=rng.normal(0,.12,features.shape)
    data_path=args.output/"synthetic_data.npz"
    np.savez_compressed(data_path,fields=data,feature_values=features,contributions=contributions)
    with publication_style(FigureStyle(font_size=7,axes_linewidth=.6)):
        reports=[demo_sequence(args.output,data,data_path,args.width_mm),
                 demo_scenarios(args.output,data,data_path,args.width_mm),
                 demo_mixed(args.output,data,data_path,args.width_mm),
                 demo_attribution(args.output,contributions,features,data_path,args.width_mm)]
    for r in reports:
        print(f"{Path(r['exports'][0]['path']).name}: {r['width_mm']:.1f} mm, "
              f"out-of-canvas={len(r['out_of_canvas_text'])}, warnings={len(r['render_warnings'])}")


if __name__ == "__main__":
    main()
