#!/usr/bin/env python3
"""Behavior tests for composition invariants, not scientific/visual approval."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from figure_composition import (FigureStyle, publication_style, panel_label,
    create_panel_grid, shared_mappable, validate_color_data, add_shared_colorbar,
    add_shared_legend, plot_trend, export_figure)

RUN = Path(tempfile.mkdtemp(prefix="figure-composition-selftest-"))


class CompositionTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_style_restores_after_exception(self):
        old = matplotlib.rcParams.copy()
        with self.assertRaises(RuntimeError):
            with publication_style(FigureStyle(font_size=7)):
                self.assertEqual(matplotlib.rcParams["font.size"], 7)
                self.assertFalse(matplotlib.rcParams["text.usetex"])
                raise RuntimeError("fixture")
        self.assertEqual(matplotlib.rcParams["font.size"], old["font.size"])
        self.assertEqual(matplotlib.rcParams["svg.fonttype"], old["svg.fonttype"])

    def test_grid_shape_shared_axes_and_reserved_colorbar(self):
        fig, axes, foot = create_panel_grid(2, 2, width_mm=180, height_mm=140,
                                          footer_rows=1, sharex=True)
        mapping = shared_mappable(vmin=0, vmax=5)
        for ax in axes.flat:
            ax.imshow([[0, 1], [2, 4]], norm=mapping.norm, cmap=mapping.cmap)
        cb = add_shared_colorbar(fig, foot[0][0,:], mapping, label="Actual unit")
        fig.canvas.draw()
        self.assertEqual(axes.shape, (2,2))
        self.assertTrue(axes[0,0].get_shared_x_axes().joined(axes[0,0], axes[1,1]))
        self.assertIs(cb.norm, mapping.norm)
        self.assertLess(cb.ax.get_position().y1, min(ax.get_position().y0 for ax in axes.flat))

    def test_label_sequence_is_stable_and_unbounded(self):
        fig, ax = plt.subplots()
        self.assertEqual(panel_label(ax, 25).get_text(), "(z)")
        self.assertEqual(panel_label(ax, 26, "Condition").get_text(), "(aa) Condition")
        with self.assertRaises(ValueError): panel_label(ax,-1)

    def test_mapping_fixed_across_panels_and_missing_not_zero(self):
        mapping = shared_mappable(vmin=0, vmax=10)
        before = mapping.to_rgba(2)
        a = validate_color_data(np.ma.array([0,2,9,np.nan],mask=[0,0,1,0]),mapping)
        self.assertEqual(a.mask.tolist(),[False,False,True,True])
        np.testing.assert_allclose(before,mapping.to_rgba(2))
        self.assertFalse(np.array_equal(mapping.to_rgba(np.ma.array([0],mask=[1]))[0],mapping.to_rgba(0)))
        with self.assertRaises(ValueError): validate_color_data([11],mapping)
        validate_color_data([11],shared_mappable(vmin=0,vmax=10,extend="max"))

    def test_discrete_overflow_and_open_upper_class(self):
        with self.assertRaises(ValueError): shared_mappable(boundaries=[0,20,20])
        mapping=shared_mappable(boundaries=[0,10,30,60],extend="max")
        validate_color_data([0,10,60,100],mapping)
        closed=shared_mappable(boundaries=[0,10,30,60])
        with self.assertRaises(ValueError): validate_color_data([60],closed)

    def test_log_requires_handling_zero_explicitly(self):
        with self.assertRaises(ValueError): shared_mappable(vmin=0,vmax=10,log=True)
        mapping=shared_mappable(vmin=1,vmax=100,log=True)
        with self.assertRaises(ValueError): validate_color_data([0,2],mapping)
        a=validate_color_data(np.ma.array([0,2],mask=[1,0]),mapping)
        self.assertEqual(a.count(),1)

    def test_diverging_zero_and_separate_quantity_blocks(self):
        annual=shared_mappable(vmin=0,vmax=200,cmap="YlOrRd")
        change=shared_mappable(vmin=-30,vmax=70,center=0,cmap="RdBu_r")
        self.assertAlmostEqual(change.norm(0),.5)
        self.assertNotEqual(annual.norm(0),change.norm(0))
        with self.assertRaises(ValueError): shared_mappable(vmin=0,vmax=10,center=0)

    def test_legend_includes_later_panel_series_and_checks_conflict(self):
        fig,axes,foot=create_panel_grid(1,2,width_mm=180,height_mm=100,footer_rows=1)
        axes[0,0].plot([1,2],label="A",color="blue")
        axes[0,1].plot([2,3],label="A",color="blue")
        axes[0,1].plot([2,1],label="B",color="red")
        _,legend=add_shared_legend(fig,foot[0][0,:],axes)
        self.assertEqual([t.get_text() for t in legend.texts],["A","B"])
        axes[0,1].plot([4,3],label="A",color="green")
        with self.assertRaises(ValueError): add_shared_legend(fig,foot[0][0,:],axes)

    def test_trend_no_fabricated_uncertainty_and_gap_preserved(self):
        fig,ax=plt.subplots()
        plot_trend(ax,[2010,2011,2012],[1,np.nan,3],label="Observed")
        self.assertEqual(len(ax.collections),0)
        self.assertTrue(np.isnan(ax.lines[0].get_ydata()[1]))
        with self.assertRaises(ValueError):
            plot_trend(ax,[1,2],[1,2],label="Bad",interval=([0,1],[2,3]))
        self.assertEqual(len(ax.lines),1)
        with self.assertRaises(ValueError):
            plot_trend(ax,[1,2],[1,2],label="Bad",interval=([2,1],[3,3]),interval_label="CI")
        self.assertEqual(len(ax.lines),1)
        plot_trend(ax,[1,2],[1,2],label="Valid",interval=([0,1],[2,3]),interval_label="95% CI, core-level")
        self.assertEqual(len(ax.collections),1)

    def test_export_keeps_physical_size_hashes_and_existing_files(self):
        source=RUN/"source.csv"; source.write_text("x,y\n1,2\n",encoding="utf-8")
        before=source.read_bytes()
        with publication_style():
            fig,axes,_=create_panel_grid(1,1,width_mm=180,height_mm=100)
            axes[0,0].plot([1,2],[1,2])
            info=export_figure(fig,RUN/"physical",dpi=160,sources=[source])
        self.assertAlmostEqual(info["width_mm"],180)
        with Image.open(RUN/"physical.png") as im:
            self.assertLessEqual(abs(im.width-180/25.4*160),1)
            self.assertLessEqual(abs(im.height-100/25.4*160),1)
        svg=ET.parse(RUN/"physical.svg").getroot()
        self.assertAlmostEqual(float(svg.attrib["width"].removesuffix("pt")),180/25.4*72,places=4)
        self.assertEqual(source.read_bytes(),before)
        for item in info["exports"]:
            self.assertEqual(item["sha256"],hashlib.sha256(Path(item["path"]).read_bytes()).hexdigest())
        with self.assertRaises(FileExistsError): export_figure(fig,RUN/"physical",dpi=160)
        with self.assertRaises(FileNotFoundError): export_figure(fig,RUN/"no-source",sources=[RUN/"absent.csv"])
        self.assertFalse((RUN/"no-source.png").exists())

    def test_clipping_is_reported_and_never_certified_as_pass(self):
        fig,ax=plt.subplots(figsize=(3,2))
        fig.text(-.5,.5,"Outside the canvas")
        info=export_figure(fig,RUN/"clipped",formats=("png",),dpi=100)
        self.assertIn("Outside the canvas",info["out_of_canvas_text"])
        self.assertNotIn("PASS",info)
        self.assertIn("not overlap",info["boundary"])

    def test_bad_shapes_and_limits_fail_before_drawing(self):
        with self.assertRaises(ValueError): create_panel_grid(0,2,width_mm=180,height_mm=100)
        with self.assertRaises(ValueError): create_panel_grid(2,2,width_mm=float("nan"),height_mm=100)
        with self.assertRaises(ValueError): shared_mappable(vmin=10,vmax=1)
        fig,ax=plt.subplots()
        with self.assertRaises(ValueError): plot_trend(ax,[1,2],[1],label="Bad")
        self.assertFalse(ax.lines)

    def test_axis_off_ticks_are_not_false_clipping(self):
        with publication_style():
            fig,ax=plt.subplots(figsize=(3,2))
            ax.set_axis_off()
            ax.imshow([[1,2],[3,4]])
            ax.set_position([0,0,1,1])
            panel_label(ax,0,"场图示例")
            # Leave a map-style hidden axis that would otherwise report ghost ticks.
            ax.set_xticks([-10,0,10]); ax.set_yticks([-10,0,10])
            # The title is real and should still be checked; position it inside.
            ax.set_title("场图示例",loc="left",y=.8)
            info=export_figure(fig,RUN/"axis-off",formats=("png",),dpi=100)
        self.assertEqual(info["out_of_canvas_text"],[])
        self.assertFalse(any("Glyph" in w for w in info["render_warnings"]))


if __name__ == "__main__":
    print("Retained test artifacts:",RUN,flush=True)
    unittest.main(verbosity=2)
