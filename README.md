# FlatDiff

在本機比對結構化設定檔與資料表的語意差異，忽略欄位與鍵值順序重排。不上傳資料、不修改原檔，只需要 Python 3.10 以上。

    python flatdiff.py --list
    python flatdiff.py old.json new.json
    python flatdiff.py --key id before.csv after.csv
    python flatdiff.py --format dotenv .env.staging .env.prod
    python flatdiff.py --json old.ini new.ini
    python -m unittest -v test_adapters

FlatDiff flattens structured UTF-8 files into canonical `path -> value` maps in
memory and reports added (`+`), removed (`-`) and modified (`~`) entries.
Reordered keys, whitespace changes and comments do not trigger false diffs.

Adapters are selected automatically by file extension, or explicitly with
`--format`. Pass `--key` for tabular formats such as CSV or TSV to align rows
by primary key column instead of row number. Pass `--ignore` (repeatable) to
skip volatile paths such as timestamps.

Exit codes: `0` semantically identical, `1` differences found, `2` usage or
parse error. `--json` prints an array of `{kind, path, old, new}` objects.

## Adding adapters

Add a Python module in `adapters/` with a one-line docstring, `EXTENSIONS`,
a `flatten(text, key=None)` function returning `dict[str, object]`, and `CASES`
triples of `(left_text, right_text, expected_kind_path_pairs)`. Run the unit
test command above before submitting.
