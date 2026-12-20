#!/usr/bin/env python3
"""Publication-size composition helpers. See references/figures4papers-integration.md.

Locally implemented using Matplotlib APIs; design study credited to Chen Liu's
figures4papers, revision 0ddfbd3fc9892e804a3fa01ae46bd0d32617f2aa (CC BY-NC 4.0).
No upstream study data or plotting implementation is bundled in this module.
Importing does not change rcParams, select a backend, or create files.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import warnings

import matplotlib as mpl
from matplotlib import colors
from matplotlib.lines import Line2D
import numpy as np


@dataclass(frozen=True)
class FigureStyle:
    """Point sizes at final physical size, not at a large intermediate canvas."""
    font_size: float = 8
    axes_linewidth: float = 0.65
    font_family: tuple[str, ...] = ("DejaVu Sans", "Microsoft YaHei", "sans-serif")


@contextmanager
def publication_style(style=None):
    """Scoped style: restore the caller's configuration even on failure."""
    style = style or FigureStyle()
    if (not np.isfinite([style.font_size, style.axes_linewidth]).all()
            or style.font_size <= 0 or style.axes_linewidth <= 0):
        raise ValueError("Font and line sizes must be positive")
    with mpl.rc_context({
        "font.family": list(style.font_family), "font.size": style.font_size,
        "axes.titlesize": style.font_size + 0.5, "axes.titleweight": "bold",
        "axes.linewidth": style.axes_linewidth,
        "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": style.font_size,
        "xtick.labelsize": style.font_size, "ytick.labelsize": style.font_size,
        "lines.linewidth": 1.1, "lines.markersize": 3,
        "svg.fonttype": "none", "pdf.fonttype": 42, "text.usetex": False,
        "figure.facecolor": "white", "savefig.facecolor": "white",
    }):
        yield


def panel_label(ax, index, title="", *, y=None):
    """Stable a..z, aa.. labels in axes-title space; avoids data coordinates."""
    if not isinstance(index, int) or index < 0:
        raise ValueError("index must be a nonnegative integer")
    n, label = index + 1, ""
    while n:
        n, r = divmod(n - 1, 26)
        label = chr(97 + r) + label
    return ax.set_title(f"({label}) {title}".rstrip(), loc="left", pad=5, **({"y": y} if y is not None else {}))


def create_panel_grid(nrows, ncols, *, width_mm, height_mm,
                      footer_rows=0, footer_ratio=0.6, sharex=False, sharey=False):
    """Return fig, 2D data axes, footer GridSpecs.

    Each footer is a 1×ncols nested GridSpec (e.g. footer[0, :2]).
    Shared legends/colorbars have reserved space, rather than overlaying data.
    Cartopy users should construct GeoAxes from GridSpec themselves.
    """
    import matplotlib.pyplot as plt
    if any(not isinstance(v, int) or v <= 0 for v in (nrows, ncols)):
        raise ValueError("Grid dimensions must be positive integers")
    if not isinstance(footer_rows, int) or footer_rows < 0 or footer_ratio <= 0:
        raise ValueError("Invalid footer specification")
    if not all(np.isfinite(v) and v > 0 for v in (width_mm, height_mm)):
        raise ValueError("Physical dimensions must be finite and positive")
    fig = plt.figure(figsize=(width_mm / 25.4, height_mm / 25.4), layout="constrained")
    grid = fig.add_gridspec(nrows + footer_rows, ncols,
                           height_ratios=[1] * nrows + [footer_ratio] * footer_rows)
    axes = np.empty((nrows, ncols), dtype=object)
    for row in range(nrows):
        for col in range(ncols):
            opts = {}
            if sharex and (row or col):
                opts["sharex"] = axes[0, 0]
            if sharey and (row or col):
                opts["sharey"] = axes[0, 0]
            axes[row, col] = fig.add_subplot(grid[row, col], **opts)
    return fig, axes, [grid[nrows + i, :].subgridspec(1, ncols) for i in range(footer_rows)]


def shared_mappable(*, vmin=None, vmax=None, center=None, boundaries=None,
                    log=False, cmap="viridis", missing="#E1E3E5", extend="neither"):
    """Build ONE explicit mapping per comparable block, never per-cell autoscale.

    Does not derive limits from data. Missing remains distinct from zero.
    Values outside fixed limits need an explicit extend policy, checked below.
    """
    if extend not in {"neither", "min", "max", "both"}:
        raise ValueError("Unknown extend policy")
    cm = mpl.colormaps[cmap].copy() if isinstance(cmap, str) else cmap.copy()
    cm.set_bad(missing)
    if boundaries is not None:
        b = np.asarray(boundaries, dtype=float)
        if (b.ndim != 1 or len(b) < 2 or not np.isfinite(b).all()
                or not (np.diff(b) > 0).all()):
            raise ValueError("Boundaries must be finite and strictly increasing")
        if center is not None or log or vmin is not None or vmax is not None:
            raise ValueError("Discrete boundaries cannot combine with other normalizations")
        norm = colors.BoundaryNorm(b, cm.N, clip=False, extend=extend)
    else:
        if vmin is None or vmax is None or not np.isfinite([vmin, vmax]).all() or vmin >= vmax:
            raise ValueError("Explicit finite vmin < vmax required")
        if center is not None:
            if log or not np.isfinite(center) or not vmin < center < vmax:
                raise ValueError("Diverging scale requires vmin < center < vmax, no log")
            norm = colors.TwoSlopeNorm(vcenter=center, vmin=vmin, vmax=vmax)
        elif log:
            if vmin <= 0:
                raise ValueError("Logarithmic scale requires positive limits")
            norm = colors.LogNorm(vmin=vmin, vmax=vmax, clip=False)
        else:
            norm = colors.Normalize(vmin=vmin, vmax=vmax, clip=False)
    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cm)
    sm.set_array([])
    sm.figure_extend = extend
    return sm


def validate_color_data(values, mappable):
    """Mask invalid data and reject silently hidden under/overflow or log zero."""
    a = np.ma.masked_invalid(np.ma.asarray(values, dtype=float))
    data = a.compressed()
    if not data.size:
        return a  # caller must label an all-missing panel
    if isinstance(mappable.norm, colors.LogNorm) and np.any(data <= 0):
        raise ValueError("Log scale has nonpositive data: declare and handle zero separately")
    norm = mappable.norm
    # BoundaryNorm includes its upper endpoint in overflow; Normalize includes vmax.
    high = data >= norm.vmax if isinstance(norm, colors.BoundaryNorm) else data > norm.vmax
    extend = mappable.figure_extend
    if (np.any(data < norm.vmin) and extend not in {"min", "both"}
            or np.any(high) and extend not in {"max", "both"}):
        raise ValueError("Data exceeds fixed color limits without an extend policy")
    return a


def add_shared_colorbar(fig, slot, mappable, *, label, ticks=None, thickness_ratio=0.018):
    """Use the exact block mapping and its overflow policy in a reserved row."""
    if not np.isfinite(thickness_ratio) or thickness_ratio <= 0:
        raise ValueError("Colorbar thickness ratio must be finite and positive")
    cax = fig.add_subplot(slot)
    cb = fig.colorbar(mappable, cax=cax, orientation="horizontal",
                      extend=mappable.figure_extend, ticks=ticks)
    cb.set_label(label)
    cax.set_box_aspect(thickness_ratio)
    return cb


def add_shared_legend(fig, slot, axes, *, ncols=3):
    """Gather from ALL data axes, preserve order, reject conflicting identities.

    Supports Line2D and Patch handles; custom/composite handles should be supplied
    directly to a dedicated legend axis by the caller.
    """
    def signature(handle):
        def rgba(value):
            return tuple(np.asarray(colors.to_rgba(value)).round(6))
        if isinstance(handle, Line2D):
            return ("line", rgba(handle.get_color()), handle.get_linestyle(),
                    handle.get_marker(), str(handle.get_markerfacecolor()),
                    str(handle.get_markeredgecolor()), handle.get_alpha())
        if isinstance(handle, mpl.patches.Patch):
            return ("patch", tuple(handle.get_facecolor()), tuple(handle.get_edgecolor()),
                    handle.get_hatch(), handle.get_alpha())
        raise ValueError("Custom legend handle: construct an explicit legend axis")
    found = {}
    for ax in np.asarray(axes, dtype=object).flat:
        handles, labels = ax.get_legend_handles_labels()
        for handle, label in zip(handles, labels):
            sig = signature(handle)
            if label in found and found[label][1] != sig:
                raise ValueError(f"Conflicting legend encoding for {label!r}")
            found.setdefault(label, (handle, sig))
    if not found:
        raise ValueError("No labeled artists for shared legend")
    lax = fig.add_subplot(slot)
    lax.set_axis_off()
    legend = lax.legend([v[0] for v in found.values()], list(found), loc="center", ncols=ncols)
    return lax, legend


def plot_trend(ax, x, y, *, label, interval=None, interval_label=None, **kwargs):
    """Draw a supplied series; uncertainty is never inferred or fabricated.

    NaNs break a line. To preserve absent timestamps, reindex before calling.
    interval=(low, high) needs a meaning such as '95% bootstrap CI, core-level'.
    """
    x, y = np.asarray(x), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or len(x) != len(y):
        raise ValueError("x and y must be aligned 1D sequences")
    if not len(y) or np.isinf(y).any():
        raise ValueError("Empty or infinite trend values")
    bounds = None
    if interval is not None:
        if not interval_label or not interval_label.strip():
            raise ValueError("Supplied uncertainty requires its statistical meaning")
        low, high = (np.asarray(v, dtype=float) for v in interval)
        if low.shape != y.shape or high.shape != y.shape or np.isinf([low, high]).any():
            raise ValueError("Interval shape/values invalid")
        valid = np.isfinite(y)
        if np.any(~np.isfinite(low[valid])) or np.any(~np.isfinite(high[valid])):
            raise ValueError("Finite observations require finite interval bounds")
        if np.any(low[valid] > y[valid]) or np.any(high[valid] < y[valid]):
            raise ValueError("Intervals must contain the supplied estimate")
        bounds = low, high, valid
    line, = ax.plot(x, y, label=label, **kwargs)
    if bounds is not None:
        low, high, valid = bounds
        ax.fill_between(x, low, high, where=valid, color=line.get_color(), alpha=0.16,
                        label=f"{label}: {interval_label}")
    return line


def export_figure(fig, basename, *, formats=("png", "pdf", "svg"), dpi=300,
                  sources=(), metadata=None):
    """Export fixed physical size plus diagnostics; never certify scientific QA.

    New filenames required. No automatic tight crop (would alter delivered size).
    Hash source files; diagnostics are candidates for visual review, not PASS.
    """
    from matplotlib.text import Text
    base = Path(basename).resolve()
    allowed = {"png", "pdf", "svg", "tif", "tiff"}
    formats = tuple(str(v).lower() for v in formats)
    if not formats or len(set(formats)) != len(formats) or not set(formats) <= allowed:
        raise ValueError("Choose unique PNG/PDF/SVG/TIF/TIFF formats")
    if not np.isfinite(dpi) or dpi <= 0:
        raise ValueError("dpi must be finite and positive")
    paths = [base.with_name(base.name + "." + ext) for ext in formats]
    report = base.with_name(base.name + ".export.json")
    for path in [*paths, report]:
        if path.exists():
            raise FileExistsError(path)
    source_refs = [{"path": str(Path(p).resolve()),
                    "sha256": hashlib.sha256(Path(p).read_bytes()).hexdigest()} for p in sources]
    # Draw at export DPI so the geometry check and actual raster use the same size.
    fig.set_dpi(dpi)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        # Axis-off map panels still contain tick Text objects with visible=True,
        # although Axes.draw does not draw them. Exclude these diagnostic ghosts.
        hidden_axis_text = set()
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                if not ax.axison or not axis.get_visible():
                    hidden_axis_text.update(id(t) for t in axis.findobj(match=Text))
        clipped = []
        fonts = []
        for artist in fig.findobj(match=Text):
            if (id(artist) in hidden_axis_text or not artist.get_visible()
                    or not artist.get_text().strip()):
                continue
            bbox = artist.get_window_extent(renderer)
            fonts.append(artist.get_fontsize())
            if (bbox.x0 < -1 or bbox.y0 < -1 or bbox.x1 > fig.bbox.width + 1
                    or bbox.y1 > fig.bbox.height + 1):
                clipped.append(artist.get_text())
        panel_sizes = [{"axis": i, "width_mm": round(ax.get_position().width * fig.get_figwidth() * 25.4, 2),
                        "height_mm": round(ax.get_position().height * fig.get_figheight() * 25.4, 2)}
                       for i, ax in enumerate(fig.axes)]
        # Freeze the solved geometry for all formats, rather than solving it again
        # with PDF/SVG font metrics and recording measurements from a different layout.
        fig.set_layout_engine("none")
        base.parent.mkdir(parents=True, exist_ok=True)
        for path in paths:
            fig.savefig(path, dpi=dpi, bbox_inches=None, facecolor="white", transparent=False)
    payload = {
        "schema_version": "1.0", "kind": "composition_export_diagnostics",
        "width_mm": fig.get_figwidth() * 25.4, "height_mm": fig.get_figheight() * 25.4,
        "dpi": dpi, "minimum_text_pt": min(fonts) if fonts else None,
        "axes_sizes": panel_sizes, "out_of_canvas_text": clipped,
        "render_warnings": sorted({str(w.message) for w in captured}),
        "sources": source_refs, "metadata": metadata or {},
        "versions": {"matplotlib": mpl.__version__, "numpy": np.__version__},
        "exports": [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],
        "boundary": "Export diagnostics only; not overlap, visual, geographic, statistical, editability or independent figure QA.",
    }
    report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload
