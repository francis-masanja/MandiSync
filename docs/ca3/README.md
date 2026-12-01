# CA3 Report — MandiSync

CAP-227 · Continuous Assessment No. 3 · Registration No. 12529273

- Live application: <https://mandi-sync-ten.vercel.app>
- Repository: <https://github.com/francis-masanja/MandiSync>

This folder contains the generated CA3 report and its assets.

## Files

| File | What it is |
| --- | --- |
| `MandiSync_CA3_Report_<reg>_<name>.pdf` | Five individual submission copies, one per member (cover + 52 numbered pages each) |
| `MandiSync_CA3_Report.html` | Printable HTML source of the body |
| `MandiSync_CA3_Slides.pptx` | 25-slide presentation built on `PPT_TEMPLATE.pptx` (logo kept on every slide) |
| `MandiSync_CA3_Slides.pdf` | PDF version of the slide deck (16:9, 25 pages) |
| `PPT_TEMPLATE.pptx` | Supplied university template |
| `assets/diagrams/` | Architecture, workflow, ER, navigation and Gantt diagrams |
| `assets/screenshots/` | 22 live captures from the running application |

The report combines the CA2 project-report structure (chapters, tables, diagrams
and individual contributions) with the CAP-227 CA3 evidence format (live
screenshots and a metadata summary).

The slide deck follows the supplied template. Each presenter has a coloured
section divider:

| Presenter | Section | Colour |
| --- | --- | --- |
| Francis Masanja | Introduction & Architecture | Blue |
| Minza Aron | User Interface | Purple |
| Amro | Security & Implementation | Green |
| Vikie | Database & Testing | Brown |
| Omer | Results & Conclusion | Red |

Every divider and section slide has a soft gradient from the bottom-right corner
in that presenter's colour. The LPU logo stays in the top-right corner on every
slide.

## Rebuild

```bash
python3 -m venv /tmp/ca3venv
/tmp/ca3venv/bin/pip install playwright python-docx matplotlib pypdf

# 1. Start the app against a migrated SQLite file
DATABASE_URL="file:/tmp/mandisync-ca3.db" npx tsx scripts/migrate-turso.ts
DATABASE_URL="file:/tmp/mandisync-ca3.db" npx tsx scripts/seed-turso.ts
DATABASE_URL="file:/tmp/mandisync-ca3.db" npm run dev

# 2. Capture screenshots, regenerate diagrams, build the PDF
/tmp/ca3venv/bin/python scripts/ca3/screenshots.py
/tmp/ca3venv/bin/python scripts/ca3/diagrams.py
/tmp/ca3venv/bin/python scripts/ca3/build_report.py

# 3. Build the presentation (template-faithful PPTX and PDF)
/tmp/ca3venv/bin/python scripts/ca3/build_pptx.py
/tmp/ca3venv/bin/python scripts/ca3/build_slides.py
```

The scripts use the Playwright Chromium build cached at
`~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`. Change the `CHROME`
constant in `screenshots.py` and `build_report.py` if your browser lives
elsewhere.

## Notes

- Screenshots are real captures, not mock-ups. The capture run creates one
  booking, verifies it at the gate, posts GROSS and TARE weights and then
  records the queue and admin views.
- Each submission PDF names only its own submitter on the cover, and its footer
  carries that member's registration number. The project content, figures and
  screenshots are shared by the whole group.
