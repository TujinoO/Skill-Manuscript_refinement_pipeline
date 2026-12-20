"""Behavior checks for palette roles, contrast math and exclusive preview writes."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import figure_style as fs


class StyleTests(unittest.TestCase):
    def setUp(self):
        self.data = fs.read_palettes()

    def test_known_contrast_values(self):
        self.assertAlmostEqual(fs.contrast('#000000', '#ffffff'), 21)
        self.assertEqual(fs.contrast('#FFFFFF', '#FFFFFF'), 1)
        self.assertAlmostEqual(fs.contrast('#777777', '#ffffff'), 4.478089, places=5)
        self.assertEqual(fs.contrast('#ffffff', '#777777'), fs.contrast('#777777', '#ffffff'))

    def test_reject_ambiguous_or_transparent_colors(self):
        for invalid in ['red', '#fff', '#12345678', '#GG0000', None]:
            with self.assertRaises(ValueError):
                fs.luminance(invalid)

    def test_text_and_nontext_roles_are_distinct(self):
        for p in self.data['palettes']:
            checks = fs.inspect_palette(self.data, p['id'])
            self.assertTrue(all(x['ratio'] >= 4.5 for x in checks['text_contrast']))
            self.assertTrue(all(x['ratio'] >= 3 for x in checks.get('mark_contrast_on_white', [])))
            for fill in p.get('fills', []):
                self.assertLess(fs.contrast(fill, '#FFFFFF'), 3)

    def test_sequential_order_and_diverging_reference(self):
        seq = next(p for p in self.data['palettes'] if p['kind'] == 'sequential')
        levels = [fs.luminance(c) for c in seq['preview_colors']]
        self.assertEqual(sorted(levels), levels)
        div = next(p for p in self.data['palettes'] if p['kind'] == 'diverging')
        self.assertTrue(div['requires_meaningful_center'])
        levels = [fs.luminance(c) for c in div['preview_colors']]
        self.assertEqual(levels[3], max(levels))
        self.assertNotIn('colors', seq)
        self.assertNotIn('colors', div)

    def test_unknown_palette_does_not_silently_use_default(self):
        with self.assertRaises(ValueError):
            fs.inspect_palette(self.data, 'unknown')

    def test_bad_role_contract_is_rejected(self):
        folder = Path(tempfile.mkdtemp(prefix='figure-style-invalid-'))
        variants = []
        a = copy.deepcopy(self.data)
        a['palettes'][0]['redundant_cues'] = []
        variants.append(a)
        b = copy.deepcopy(self.data)
        b['palettes'].append(b['palettes'][0])
        variants.append(b)
        c = copy.deepcopy(self.data)
        c['palettes'][-1]['requires_meaningful_center'] = False
        variants.append(c)
        for i, value in enumerate(variants):
            p = folder / f'case-{i}.json'
            p.write_text(json.dumps(value), encoding='utf-8')
            with self.assertRaises(ValueError):
                fs.read_palettes(p)

    def test_svg_uses_real_palette_and_never_overwrites(self):
        folder = Path(tempfile.mkdtemp(prefix='figure-style-svg-'))
        p = folder / 'preview.svg'
        fs.write_preview(self.data, p)
        before = p.read_bytes()
        root = ET.fromstring(before)
        self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
        fills = {e.attrib.get('fill') for e in root.iter()}
        self.assertTrue(set(self.data['palettes'][0]['colors']) <= fills)
        self.assertTrue(set(self.data['palettes'][-1]['preview_colors']) <= fills)
        with self.assertRaises(FileExistsError):
            fs.write_preview(self.data, p)
        self.assertEqual(before, p.read_bytes())


if __name__ == '__main__':
    unittest.main()
