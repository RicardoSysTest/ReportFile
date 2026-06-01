# AGENTS.md

Single-app Django project that ingests a CSV of software test results and renders a dashboard with HTML/PDF export. App lives in `report/`; Django project in `sw_test_report/`.

## Run it

```bash
pip install -r requirements.txt
python manage.py makemigrations report
python manage.py migrate
python manage.py runserver
```

Then http://127.0.0.1:8000. `setup_and_run.sh` wraps the same flow (runs `makemigrations` without the app name — both work).

## Routes (from `report/urls.py` + `sw_test_report/urls.py`)

- `/` — `dashboard` (charts + filterable table)
- `/import/` — `import_csv` (uploads `Release_Recomendation_Export.csv`)
- `/edit/<int:pk>/` — `edit_result` (verdict + comments only)
- `/export/html/`, `/export/pdf/`
- `/admin/` — Django admin (default)

## Non-obvious repo facts

- **PDF export uses xhtml2pdf 0.2.17** (pure-Python, no native deps, works on Windows out of the box). `views.export_pdf` renders `report_export_print.html` (table-only, no CSS grid/flexbox, no Bootstrap CDN, no Chart.js script, no `em` units in `letter-spacing`, Helvetica sans-serif). The browser HTML export still uses `report_export.html` via `export_html`. Keep the two templates in sync if you change the data shape.
- **xhtml2pdf has no running page headers/footers** in this version. There is no `<pdf:pagefooter>` element and no CSS3 `@bottom-center` margin box support. `<pdf:pagenumber/>` only renders the current page number *where placed*, not on every page. The print template omits "Page X of Y" footers; if you need them, post-process the PDF with PyPDF2/PyMuPDF or switch PDF libraries.
- **CSV import wipes the table.** `import_csv` does `TestResult.objects.all().delete()` before re-inserting — every import replaces all data.
- **Expected CSV columns** (case-sensitive, exact spelling; mismatches throw `KeyError`): `Project Area`, `STR/REQ/SDD ID`, `ASIL`, `Safety Maturity Level`, `State`, `Module_id`, `Module`, `Component`, `URL`, `[pv]projectvariants`, `pvRestriction`, `Custom Attribute 1`, `Requirement Binding`, `Stakeholder Module_ID`, `Stakeholder Module`, `name`, `External Type`, `Verification Criteria`, `Type`, `Foreign ID`, `Verdict`.
- **Overall status rule** (in `views.dashboard` and both export views): any `Failed` → `R`; else any `NoResult` → `Y`; else `G`.
- **SQLite at repo root** (`db.sqlite3`) is committed. Wipe it + delete `report/migrations/0001_initial.py` then re-run `makemigrations report` / `migrate` for a clean slate.
- **Settings are dev-only:** `DEBUG = True`, `ALLOWED_HOSTS = ['*']`, hardcoded `SECRET_KEY`. Don't ship as-is.

## Latent bug to be aware of

`report/views.py` does **not** import `Q` from `django.db.models`. `dashboard` works around it via `__import__('django.db.models', fromlist=['Q']).Q(...)` (lines 31-33). `export_html` uses bare `Q(...)` (lines 127-129) and will raise `NameError` when hit. Add `from django.db.models import Q` and drop the `__import__` hack.

## Templates — which one is active

`views.dashboard` renders `report/dashboard.html`. `export_html` renders `report/report_export.html` (browser, full grid/flex layout). `export_pdf` renders `report/report_export_print.html` (table-only, xhtml2pdf-safe). The other files in `report/templates/report/` (`dashboard_original.html`, `dashboard_accordion_layout_01.html`, `dashboard_tabla_flexible.html`, `report_export_orginal.html`) are unused alternatives — don't edit them expecting changes to show up.

## Not configured in this repo

No tests, no linter, no formatter, no typecheck, no CI, no `.gitignore`, no pre-commit, no `opencode.json`. `index.html` and `style.css` at the repo root are stale empty dev artifacts, not part of the app.
