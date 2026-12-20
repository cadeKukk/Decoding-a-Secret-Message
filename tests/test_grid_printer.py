"""Tests for grid_printer.print_character_grid.

Each test writes a small HTML table, serves it from a local http.server
(standard library only, no network access needed) and checks what the
script prints. Run from the repository root:

    python -m unittest discover tests
"""

import contextlib
import functools
import http.server
import io
import os
import pathlib
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from grid_printer import print_character_grid  # noqa: E402


def table(rows):
    """An HTML page with a header row and one <tr> per (x, char, y) row."""
    body = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return (
        "<!doctype html><html><body><table>"
        "<tr><th>x</th><th>Character</th><th>y</th></tr>"
        f"{body}</table></body></html>"
    )


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class GridPrinterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = tempfile.TemporaryDirectory()
        handler = functools.partial(QuietHandler, directory=cls.site.name)
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.site.cleanup()

    def run_page(self, name, html):
        with open(os.path.join(self.site.name, name), "w", encoding="utf-8") as f:
            f.write(html)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            print_character_grid(f"{self.base}/{name}")
        return out.getvalue(), err.getvalue()

    def test_bundled_example_matches_expected_output(self):
        html = (ROOT / "docs" / "example-grid.html").read_text(encoding="utf-8")
        expected = (ROOT / "docs" / "expected-output.txt").read_text(encoding="utf-8")
        out, err = self.run_page("example.html", html)
        self.assertEqual(out, expected)
        self.assertEqual(err, "")

    def test_y_counts_up_from_the_bottom(self):
        out, _ = self.run_page("rows.html", table([(0, "A", 0), (0, "B", 1)]))
        self.assertEqual(out, "B\nA\n")

    def test_negative_coordinates_are_skipped(self):
        rows = [(0, "A", 0), (2, "B", 0), (1, "C", 1), (-1, "N", 0), (0, "M", -1)]
        out, _ = self.run_page("negative.html", table(rows))
        self.assertEqual(out, " C \nA B\n")

    def test_space_cell_keeps_its_place(self):
        rows = [(0, "A", 0), (1, " ", 0), (2, "B", 0), (0, "C", 1), (2, "D", 1)]
        out, _ = self.run_page("space.html", table(rows))
        self.assertEqual(out, "C D\nA B\n")

    def test_non_breaking_space_cell_keeps_its_place(self):
        rows = [(0, "A", 0), (1, "&nbsp;", 0), (2, "B", 0)]
        out, _ = self.run_page("nbsp.html", table(rows))
        self.assertEqual(out, "A B\n")

    def test_rows_that_do_not_fit_are_skipped(self):
        html = table([(0, "A", 0), ("x", "B", 0), (1, "C", "1.5")]).replace(
            "</table>", "<tr><td>2</td><td>D</td></tr></table>"
        )
        out, _ = self.run_page("bad-rows.html", html)
        self.assertEqual(out, "A\n")

    def test_page_without_a_table(self):
        out, err = self.run_page("empty.html", "<p>nothing here</p>")
        self.assertEqual(out, "")
        self.assertEqual(err, "No table found in the document.\n")

    def test_table_without_usable_rows(self):
        out, err = self.run_page("no-rows.html", table([("a", "b", "c")]))
        self.assertEqual(out, "")
        self.assertEqual(err, "No valid character positions found in the document.\n")


if __name__ == "__main__":
    unittest.main()
