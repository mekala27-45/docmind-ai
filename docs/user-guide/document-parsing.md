# Document Parsing

DocMind AI extracts structured text from multiple file formats, preserving page numbers, section headings, and table content.

---

## Supported Formats

| Extension | Format | Parser | Library |
|-----------|--------|--------|---------|
| `.pdf` | PDF Document | `parse_pdf` | [pdfplumber](https://github.com/jsvine/pdfplumber) |
| `.docx` | Word Document | `parse_docx` | [python-docx](https://python-docx.readthedocs.io/) |
| `.txt` | Plain Text | `parse_text` | Built-in |
| `.md` | Markdown | `parse_markdown` | Built-in |

---

## How Parsing Works

### The Router

All parsing goes through a central router that detects the file type by extension and dispatches to the correct parser.

```python
from docmind_ai.parsing.router import parse_file, parse_bytes

# Parse from a file path
doc = parse_file("report.pdf")

# Parse from raw bytes (e.g., Streamlit file uploader)
doc = parse_bytes(uploaded_file.read(), "report.pdf")
```

Both functions return a `ParsedDocument` containing:

- **`meta`** -- `DocumentMeta` with filename, file type, page count, word count, character count, and file size
- **`blocks`** -- list of `TextBlock` objects, each with text content, page number, section name, and block type
- **`full_text`** -- concatenated plain text from all blocks

### PDF Parsing

The PDF parser uses **pdfplumber** to extract text page by page. It also detects and extracts tables as separate blocks.

```python
from docmind_ai.parsing.pdf_parser import parse_pdf

doc = parse_pdf("research_paper.pdf")
print(f"Pages: {doc.meta.page_count}")

for block in doc.blocks:
    if block.block_type == "table":
        print(f"Table on page {block.page_number}")
    else:
        print(f"Text on page {block.page_number}: {block.text[:80]}...")
```

Key behaviors:

- Each page produces at least one `TextBlock` with `page_number` set
- Tables are formatted as pipe-delimited rows and stored as `block_type="table"`
- Text is cleaned (normalized whitespace, stripped control characters) via `clean_text()`

### DOCX Parsing

The DOCX parser uses **python-docx** to extract paragraphs, headings, and tables from Word documents.

```python
from docmind_ai.parsing.docx_parser import parse_docx

doc = parse_docx("manual.docx")
for block in doc.blocks:
    if block.block_type == "heading":
        print(f"Section: {block.text}")
```

Key behaviors:

- Paragraphs styled as `Heading 1`, `Heading 2`, etc. are detected and tracked as the current section name
- Subsequent paragraph blocks inherit the section name until a new heading appears
- Tables are extracted row by row and stored as pipe-delimited text blocks

### Text and Markdown Parsing

Plain text files are split into paragraph blocks on double newlines. Markdown files receive additional processing:

- Lines starting with `#` are recognized as headings and tracked as sections
- Markdown syntax (bold, italic, links, lists) is stripped from `full_text` for cleaner downstream processing
- The original structure is preserved in the `blocks` list

```python
from docmind_ai.parsing.text_parser import parse_text, parse_markdown

txt_doc = parse_text("notes.txt")
md_doc = parse_markdown("guide.md")
```

---

## Data Models

### `DocumentMeta`

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Auto-generated 8-char UUID |
| `filename` | `str` | Original filename |
| `file_type` | `str` | File extension (`pdf`, `docx`, `txt`, `md`) |
| `page_count` | `int` | Number of pages (0 for non-paginated formats) |
| `char_count` | `int` | Total character count |
| `word_count` | `int` | Total word count |
| `file_size_bytes` | `int` | File size on disk |
| `uploaded_at` | `datetime` | UTC timestamp |

### `TextBlock`

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Extracted text content |
| `page_number` | `int \| None` | Source page (PDFs) |
| `section` | `str \| None` | Current section heading |
| `block_type` | `str` | One of `paragraph`, `heading`, `table`, `list` |

### `ParsedDocument`

| Field | Type | Description |
|-------|------|-------------|
| `meta` | `DocumentMeta` | File metadata |
| `blocks` | `list[TextBlock]` | Extracted text blocks |
| `full_text` | `str` | Concatenated plain text |
| `is_empty` | `bool` (property) | Whether the document has no text |

---

## Error Handling

All parsers raise `ParsingError` on failure and `UnsupportedFormatError` for unknown file extensions:

```python
from docmind_ai.core.exceptions import ParsingError, UnsupportedFormatError

try:
    doc = parse_file("unknown.xyz")
except UnsupportedFormatError as e:
    print(f"Format not supported: {e}")
except ParsingError as e:
    print(f"Parsing failed: {e}")
```
