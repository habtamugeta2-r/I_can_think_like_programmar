# Problem Gym · Think Like a Programmer

A searchable practice app built from the attached **20,000 Software Development Problems** PDF. It turns the challenge list into a small, static web app: browse 20 difficulty bands and 25 software disciplines, search complete problem statements, and keep a private completion checklist in your browser.

The collection is intentionally problem-only—**there are no solutions**. Its suggested loop is to design, implement in Python, test, debug, and explain your trade-offs. Each challenge stands on its own.

## Run locally

Requirements: Node.js 20.19+ (or 22.12+) and Python 3 for the data tests.

```sh
npm install
npm run dev
```

Open the local URL printed by Vite. The app has no runtime backend or third-party service. Marked problems are stored in the current browser's `localStorage`; they are not synced across devices.

Build the static site with:

```sh
npm run build
```

The output is written to `dist/` and can be deployed as a static Vite site (for example, on Vercel).

## Data checks

```sh
npm test
```

The tests verify the 20,000 sequential problem IDs, all 20 bands, core record fields, categories, and PDF page-boundary extraction.

## Regenerate the catalog from the PDF

The extracted catalog is checked in under `public/data/`; the original PDF is not duplicated in the repository. To regenerate it, install the development-only extractor dependency and provide the source PDF:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/extract_problems.py /path/to/20_000_developer_problems-1.pdf
```

The extractor writes `public/data/problems.json` and `public/data/bands.json`. Every problem includes its ID, difficulty band, title, system, category, challenge text, and source PDF page number. No generated answer key or solutions are included.
