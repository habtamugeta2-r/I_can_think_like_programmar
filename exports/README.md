# Exports

## `software-engineering-gym.pdf`

The complete collection in one PDF (about 9,170 pages, 31 MB at the time of writing): all 20,000 problems, rendered from the canonical Markdown so it cannot drift from the bank, plus a cover, usage notes, the difficulty-band table and a contents index.

The PDF is intentionally generated from `problems/*.md` rather than from a separate source. Rebuild it with:

```bash
pip install fpdf2 pypdf
python3 tools/gen/render_pdf.py
```

Verify that the export contains the whole collection:

```bash
python3 tools/gen/verify_pdf.py
```

The verifier checks the page count, the PDF outline, text presence across sampled pages, that the first and last problems are present, and that sampled problem IDs increase.

Page numbers and file size depend on the PDF viewer and font metrics; the repository copy is the authoritative export. The Markdown files remain the canonical source, and the machine-readable catalog in `../catalog/` is the best way to search or filter the collection.
