import unittest
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image, ImageOps

from cable_labelmaker.renderer import (
    DEFAULT_LENGTH_MM,
    FONT_CANDIDATES,
    PRINT_HEIGHT_PX,
    RESOURCE_ROOT,
    _fitted_font,
    _font_path,
    _split_lines,
    mm_to_px,
    render_many,
    render_wrap_label,
)


class WrapLabelRendererTests(unittest.TestCase):
    def test_font_candidates_include_packaged_and_linux_fallbacks(self):
        self.assertEqual(
            RESOURCE_ROOT / "fonts" / "RobotoCondensed-Bold.ttf",
            FONT_CANDIDATES[3],
        )
        self.assertTrue(
            any(
                str(candidate).startswith("/usr/share/fonts/")
                for candidate in FONT_CANDIDATES[4:]
            )
        )

    def test_font_path_uses_a_later_available_candidate(self):
        with TemporaryDirectory() as directory:
            fallback = Path(directory) / "fallback.ttf"
            fallback.touch()
            with patch(
                "cable_labelmaker.renderer.FONT_CANDIDATES",
                (Path(directory) / "missing.ttf", fallback),
            ):
                _font_path.cache_clear()
                self.assertEqual(fallback, _font_path())
            _font_path.cache_clear()

    def test_default_label_has_physical_dimensions(self):
        image = render_wrap_label("MAC MINI")

        self.assertEqual((mm_to_px(DEFAULT_LENGTH_MM), PRINT_HEIGHT_PX), image.size)

    def test_batch_pngs_repeat_each_stack_at_least_three_times(self):
        labels = ["SWITCH 08", "RACK -> NAS", "UPS | PDU | RACK"]
        with TemporaryDirectory() as directory:
            paths = render_many(labels, Path(directory), length_mm=39)
            self.assertEqual(len(labels), len(paths))
            for lines, path in enumerate(paths, start=1):
                with self.subTest(lines=lines), Image.open(path) as image:
                    # Each rotated line forms a band of columns containing ink.
                    ink = ImageOps.invert(image.convert("L"))
                    columns, _ = ink.getprojection()
                    bands = sum(occupied for occupied, _ in groupby(columns))
                    self.assertGreaterEqual(bands, 3 * lines)
                    self.assertEqual(0, bands % lines)

    def test_endpoint_separator_creates_two_lines(self):
        self.assertEqual(
            ("MAC MINI", "SWITCH 08"), _split_lines("MAC MINI -> SWITCH 08")
        )

    def test_repeated_separators_create_three_lines(self):
        self.assertEqual(
            ("ROUTER P3", "FLEX P9", "2.5G UPLINK"),
            _split_lines("ROUTER P3 | FLEX P9 | 2.5G UPLINK"),
        )

    def test_more_than_three_lines_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at most three"):
            render_wrap_label("ONE | TWO | THREE | FOUR")

    def test_long_text_stays_inside_printable_area(self):
        image = render_wrap_label("STUDIO MAC MINI -> NETWORK SWITCH 08")
        inverted = image.convert("L").point(lambda value: 255 - value)
        bbox = inverted.getbbox()

        self.assertIsNotNone(bbox)
        self.assertGreaterEqual(bbox[1], 4)
        self.assertLessEqual(bbox[3], PRINT_HEIGHT_PX - 4)

    def test_three_line_router_label_stays_inside_printable_area(self):
        image = render_wrap_label("ROUTER P3 | FLEX P9 | 2.5G UPLINK")
        inverted = image.convert("L").point(lambda value: 255 - value)
        bbox = inverted.getbbox()

        self.assertIsNotNone(bbox)
        self.assertGreaterEqual(bbox[1], 4)
        self.assertLessEqual(bbox[3], PRINT_HEIGHT_PX - 4)

    def test_all_label_layouts_use_compact_type(self):
        self.assertEqual(20, _fitted_font(("A",), 116).size)
        self.assertEqual(20, _fitted_font(("A", "B"), 116).size)
        self.assertEqual(20, _fitted_font(("RACK", "FLEX", "UPLINK"), 116).size)

    def test_blank_label_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cannot be blank"):
            render_wrap_label("   ")

    def test_unreadably_long_label_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "too long"):
            render_wrap_label("X" * 200)


if __name__ == "__main__":
    unittest.main()
