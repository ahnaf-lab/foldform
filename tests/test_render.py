import os
import tempfile
import unittest
import xml.etree.ElementTree as ET

from foldform import generate_crease_pattern, render_svg, save_svg


class RenderSvgTests(unittest.TestCase):
    def setUp(self):
        self.pattern = generate_crease_pattern("svg-render-seed", rows=3, cols=3)

    def test_output_is_well_formed_xml(self):
        svg = render_svg(self.pattern)
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))

    def test_rendering_is_deterministic(self):
        a = render_svg(self.pattern)
        b = render_svg(self.pattern)
        self.assertEqual(a, b)

    def test_every_crease_becomes_a_line(self):
        svg = render_svg(self.pattern)
        self.assertEqual(svg.count("<line"), len(self.pattern.creases))

    def test_mountain_and_valley_lines_use_distinct_colors(self):
        svg = render_svg(self.pattern)
        mountains = sum(1 for c in self.pattern.creases if c.fold == "M")
        valleys = sum(1 for c in self.pattern.creases if c.fold == "V")
        self.assertEqual(svg.count('class="crease mountain"'), mountains)
        self.assertEqual(svg.count('class="crease valley"'), valleys)

    def test_boundary_is_drawn_as_a_solid_cut_rect(self):
        svg = render_svg(self.pattern)
        self.assertIn('class="cut"', svg)
        self.assertNotIn("stroke-dasharray", svg.split('class="cut"')[1].split("/>")[0])

    def test_sheet_dimensions_match_grid_plus_margin(self):
        svg = render_svg(self.pattern, margin=5.0)
        expected_side = self.pattern.cols * self.pattern.cell_size + 2 * 5.0
        self.assertIn(f'width="{expected_side:.3f}mm"', svg)
        self.assertIn(f'height="{expected_side:.3f}mm"', svg)

    def test_rejects_negative_margin(self):
        with self.assertRaises(ValueError):
            render_svg(self.pattern, margin=-1.0)

    def test_rejects_non_positive_stroke_width(self):
        with self.assertRaises(ValueError):
            render_svg(self.pattern, stroke_width=0.0)

    def test_seed_is_escaped_in_title(self):
        pattern = generate_crease_pattern("<evil & seed>", rows=2, cols=2)
        svg = render_svg(pattern)
        self.assertNotIn("<evil", svg)
        self.assertIn("&lt;evil", svg)


class SaveSvgTests(unittest.TestCase):
    def test_save_svg_writes_identical_content_to_disk(self):
        pattern = generate_crease_pattern("save-svg-seed", rows=2, cols=2)
        expected = render_svg(pattern)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "pattern.svg")
            returned = save_svg(pattern, path)
            with open(path, "r", encoding="utf-8") as handle:
                on_disk = handle.read()
        self.assertEqual(returned, expected)
        self.assertEqual(on_disk, expected)


if __name__ == "__main__":
    unittest.main()
