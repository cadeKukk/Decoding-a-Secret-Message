# Decoding a secret message

`grid_printer.py` decodes a message hidden in a published Google Doc. The document holds a table where each row gives an x coordinate, a character and a y coordinate; the script fetches the page, reads that table and prints the characters in their positions, so the message appears as a picture made of text.

![The example table's 20 rows of x, character and y on the left; the same rows placed as cells on a 7 by 5 grid with y counting up from the bottom, the row (1, #, 2) highlighted as the bar of the H; and on the right the five lines the script prints, which spell HI.](docs/how-it-works.png)

*The bundled example, step by step. The table and the printed lines are the real input and output of `print_character_grid()`; the middle grid is drawn from that output to show where each row lands.*

## Example

[docs/example-grid.html](docs/example-grid.html) is a small table of 20 cells. Run through the script, it prints:

```text
# # ###
# #  # 
###  # 
# #  # 
# # ###
```

## Run it

Needs Python 3 with `requests` and `beautifulsoup4`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests beautifulsoup4
```

To try it on the example table, serve the `docs` folder and pass its address:

```sh
python -m http.server 8000 --directory docs &
python -c "from grid_printer import print_character_grid; print_character_grid('http://localhost:8000/example-grid.html')" > output.txt
diff output.txt docs/expected-output.txt && echo "matches"
kill %1
```

To decode a document of your own, publish it to the web (File > Share > Publish to web in Google Docs) and pass the published URL:

```python
from grid_printer import print_character_grid

print_character_grid("https://docs.google.com/document/d/e/YOUR_DOCUMENT/pub")
```

`python grid_printer.py` on its own fetches the example document written into the script. That document is no longer public (Google answers 401 as of November 2026), so the script prints `No table found in the document.`

## How it reads the table

- It uses the first `<table>` on the page and skips its first row as the header.
- Each data row must have exactly three cells, in the order x, character, y, with whole numbers for the coordinates. Rows with fewer or more cells, or a coordinate that isn't a whole number, are skipped. Negative numbers are not skipped (see Known issues).
- The grid is as wide as the largest x and as tall as the largest y. Positions with no character are filled with spaces, so rows can end in trailing spaces.
- y counts up from the bottom, so the highest row is printed first.
- Problems (no table, no usable rows, a request that fails to connect) are printed to standard error. An HTTP error page such as a 401 or 404 is read like any other page, so it shows up as `No table found in the document.`

## Known issues

Two kinds of row come out wrong. Both were checked against the current script with small tables served locally.

- **Negative coordinates wrap around.** Python reads a negative list index from the end, so a row with x = -1 lands in the last column and a row with y = -1 lands in the top row, overwriting whatever was there. With A at (0, 0), B at (2, 0) and C at (1, 1), adding N at (-1, 0) and M at (0, -1) prints `MC ` over `A N` instead of ` C ` over `A B`.
- **A cell holding only a space disappears.** The character is trimmed with `strip()`, which also removes spaces and non-breaking spaces, so the cell adds nothing and the rest of its line moves one place left. Rows A, space, B at x = 0, 1, 2 print `AB` instead of `A B`.

## Files

| File | What it is |
| --- | --- |
| `grid_printer.py` | The decoder: `print_character_grid(url)` |
| `docs/example-grid.html` | Example coordinate table that spells HI |
| `docs/expected-output.txt` | What the script prints for the example |
| `docs/how-it-works.png` | The picture at the top of this page |

The same script is also in [Decoding-Secret-Message](https://github.com/cadeKukk/Decoding-Secret-Message), which has a different example and a demo that runs without a server.
