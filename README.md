# SW Qualification Test Report — Django App

## Quick Start

```bash
pip install -r requirements.txt
python manage.py makemigrations report
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000

## Usage
1. **Import CSV** — Go to /import/ and upload Release_Recomendation_Export.csv
2. **Dashboard** — View charts, status frame, and full data table with filters
3. **Edit** — Click Edit on any row to update Verdict and Comments
4. **Export HTML** — Download static HTML report
5. **Export PDF** — Download PDF (requires WeasyPrint: pip install weasyprint)

## Status Legend
- 🟢 G — Available with positive results (all Passed)
- 🟡 Y — Available with restrictions (some NoResult)
- 🔴 R — Not available / negative results (any Failed)
