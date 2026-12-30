# FlatDiff

[中文](#中文) | [English](#english)

## 中文

比對兩份設定檔或資料表，只列出內容真正不同的地方。鍵值或欄位換了順序、空白或註解改了，都不算差異。全程在本機執行，不上傳資料、不修改原檔。

支援 JSON、CSV、TSV、INI、TOML、XML、`.env`、Dockerfile、SRT 字幕等格式，完整清單用 `--list` 查看。

### 使用

需要 Python 3.11 以上，不用安裝其他套件。

    python flatdiff.py --list
    python flatdiff.py old.json new.json
    python flatdiff.py --key id before.csv after.csv
    python flatdiff.py --format dotenv_cfg .env.staging .env.prod
    python flatdiff.py --json old.ini new.ini

輸出的 `+` 是新增、`-` 是刪除、`~` 是修改。例如

    + row[id=3].name = "cup"
    ~ row[id=2].price: "50" -> "45"

- 格式依副檔名自動判斷，認不出來時用 `--format` 指定。
- 比對表格時用 `--key` 指定主鍵欄位，會依主鍵對齊，不受列的順序影響。
- 用 `--ignore` 略過時間戳記這類常變動的路徑，可重複使用。
- `--json` 輸出由 `{kind, path, old, new}` 組成的陣列。

結束代碼：`0` 內容相同，`1` 有差異，`2` 用法或解析錯誤。

### 新增格式

在 `adapters/` 加一個 Python 模組，內容包含一行 docstring、`EXTENSIONS`、回傳 `dict[str, object]` 的 `flatten(text, key=None)`，以及由 `(left_text, right_text, expected_kind_path_pairs)` 組成的 `CASES`。送出前先跑測試

    python -m unittest -v test_adapters

## English

FlatDiff compares two config files or data tables and lists only what actually changed. Reordered keys or columns, whitespace and comments do not count as differences. It runs entirely on your machine, uploads nothing and never modifies the input files.

It supports JSON, CSV, TSV, INI, TOML, XML, `.env`, Dockerfile, SRT subtitles and more. Run `--list` for the full set.

### Usage

Requires Python 3.11 or later. No other packages needed.

    python flatdiff.py --list
    python flatdiff.py old.json new.json
    python flatdiff.py --key id before.csv after.csv
    python flatdiff.py --format dotenv_cfg .env.staging .env.prod
    python flatdiff.py --json old.ini new.ini

In the output, `+` means added, `-` removed and `~` modified. For example

    + row[id=3].name = "cup"
    ~ row[id=2].price: "50" -> "45"

- Adapters are selected by file extension. Use `--format` when the extension is not recognized.
- Pass `--key` for tabular formats to align rows by primary key instead of row number.
- Pass `--ignore` (repeatable) to skip volatile paths such as timestamps.
- `--json` prints an array of `{kind, path, old, new}` objects.

Exit codes: `0` semantically identical, `1` differences found, `2` usage or parse error.

### Adding adapters

Add a Python module in `adapters/` with a one-line docstring, `EXTENSIONS`, a `flatten(text, key=None)` function returning `dict[str, object]`, and `CASES` triples of `(left_text, right_text, expected_kind_path_pairs)`. Run the tests before submitting

    python -m unittest -v test_adapters
