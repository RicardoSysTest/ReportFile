import io
import os
import pandas as pd
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Count
from .models import TestResult
from .forms import TestResultForm
import json


def dashboard(request):
    results = TestResult.objects.all()
    total = results.count()
    passed = results.filter(verdict='Passed').count()
    failed = results.filter(verdict='Failed').count()
    no_result = results.filter(verdict='NoResult').count()

    # Overall status logic
    if failed > 0:
        overall_status = 'R'
    elif no_result > 0:
        overall_status = 'Y'
    else:
        overall_status = 'G'

    # Per-module stats
    modules = results.values('module').annotate(
        total=Count('id'),
        passed=Count('id', filter=__import__('django.db.models', fromlist=['Q']).Q(verdict='Passed')),
        failed=Count('id', filter=__import__('django.db.models', fromlist=['Q']).Q(verdict='Failed')),
        no_result=Count('id', filter=__import__('django.db.models', fromlist=['Q']).Q(verdict='NoResult')),
    )

    chart_labels = json.dumps([m['module'] for m in modules])
    chart_passed = json.dumps([m['passed'] for m in modules])
    chart_failed = json.dumps([m['failed'] for m in modules])
    chart_no_result = json.dumps([m['no_result'] for m in modules])

    context = {
        'results': results,
        'total': total,
        'passed': passed,
        'failed': failed,
        'no_result': no_result,
        'overall_status': overall_status,
        'chart_labels': chart_labels,
        'chart_passed': chart_passed,
        'chart_failed': chart_failed,
        'chart_no_result': chart_no_result,
        'modules': modules,
    }
    return render(request, 'report/dashboard.html', context)


def import_csv(request):
    if request.method == 'POST' and request.FILES.get('csv_file'):
        csv_file = request.FILES['csv_file']
        df = pd.read_csv(csv_file)
        df = df.where(pd.notnull(df), None)
        TestResult.objects.all().delete()
        count = 0
        for _, row in df.iterrows():
            TestResult.objects.create(
                project_area=str(row.get('Project Area', '') or ''),
                str_req_sdd_id=int(row['STR/REQ/SDD ID']),
                asil=str(row.get('ASIL', '') or ''),
                safety_maturity_level=str(row.get('Safety Maturity Level', '') or ''),
                state=str(row.get('State', '') or ''),
                module_id=int(row['Module_id']) if row.get('Module_id') else None,
                module=str(row.get('Module', '') or ''),
                component=str(row.get('Component', '') or ''),
                url=str(row.get('URL', '') or ''),
                project_variants=str(row.get('[pv]projectvariants', '') or ''),
                pv_restriction=str(row.get('pvRestriction', '') or ''),
                custom_attribute_1=str(row.get('Custom Attribute 1', '') or ''),
                requirement_binding=str(row.get('Requirement Binding', '') or ''),
                stakeholder_module_id=str(row.get('Stakeholder Module_ID', '') or ''),
                stakeholder_module=str(row.get('Stakeholder Module', '') or ''),
                name=str(row.get('name', '') or ''),
                external_type=str(row.get('External Type', '') or ''),
                verification_criteria=str(row.get('Verification Criteria', '') or ''),
                type=str(row.get('Type', '') or ''),
                foreign_id=str(row.get('Foreign ID', '') or ''),
                verdict=str(row.get('Verdict', '') or ''),
                comments='',
            )
            count += 1
        messages.success(request, f'{count} records imported successfully.')
        return redirect('dashboard')
    return render(request, 'report/import.html')


def edit_result(request, pk):
    result = get_object_or_404(TestResult, pk=pk)
    if request.method == 'POST':
        form = TestResultForm(request.POST, instance=result)
        if form.is_valid():
            form.save()
            messages.success(request, f'Record {result.str_req_sdd_id} updated.')
            return redirect('dashboard')
    else:
        form = TestResultForm(instance=result)
    return render(request, 'report/edit.html', {'form': form, 'result': result})


def export_html(request):

    results = TestResult.objects.all()
    total     = results.count()
    passed    = results.filter(verdict='Passed').count()
    failed    = results.filter(verdict='Failed').count()
    no_result = results.filter(verdict='NoResult').count()

    if failed > 0:
        overall_status = 'R'
    elif no_result > 0:
        overall_status = 'Y'
    else:
        overall_status = 'G'

    # ── Chart data por módulo ──────────────────────
    modules = (
        results.values('module')
        .annotate(
            passed=Count('id', filter=Q(verdict='Passed')),
            failed=Count('id', filter=Q(verdict='Failed')),
            no_result=Count('id', filter=Q(verdict='NoResult')),
        )
        .order_by('module')
    )

    context = {
        'results':           results,
        'total':             total,
        'passed':            passed,
        'failed':            failed,
        'no_result':         no_result,
        'overall_status':    overall_status,
        'modules':        modules,                          # ← agregar
        'chart_labels':   json.dumps([m['module'] for m in modules]),   # ← agregar
        'chart_passed':   json.dumps([m['passed']    for m in modules]),# ← agregar
        'chart_failed':   json.dumps([m['failed']    for m in modules]),# ← agregar
        'chart_no_result':json.dumps([m['no_result'] for m in modules]),# ← agregar
        'is_export':      True,
    }
    return render(request, 'report/report_export.html', context)


def _xhtml2pdf_link_callback(uri, rel):
    import os
    from django.conf import settings
    if uri.startswith(('http://', 'https://', 'data:')):
        return uri
    if settings.MEDIA_ROOT and uri.startswith(settings.MEDIA_URL):
        path = os.path.join(settings.MEDIA_ROOT, uri.replace(settings.MEDIA_URL, '', 1).lstrip('/'))
        if os.path.isfile(path):
            return path
    static_root = settings.STATIC_ROOT or settings.BASE_DIR
    return os.path.join(static_root, uri.lstrip('/'))


def export_pdf(request):
    from django.template.loader import render_to_string
    from xhtml2pdf import pisa
    results = TestResult.objects.all()
    total = results.count()
    passed = results.filter(verdict='Passed').count()
    failed = results.filter(verdict='Failed').count()
    no_result = results.filter(verdict='NoResult').count()
    if failed > 0:
        overall_status = 'R'
    elif no_result > 0:
        overall_status = 'Y'
    else:
        overall_status = 'G'
    context = {
        'results': results,
        'total': total,
        'passed': passed,
        'failed': failed,
        'no_result': no_result,
        'overall_status': overall_status,
        'is_export': True,
    }
    html_string = render_to_string('report/report_export_print.html', context)
    pdf_buffer = io.BytesIO()
    result = pisa.CreatePDF(
        src=html_string,
        dest=pdf_buffer,
        encoding='utf-8',
        link_callback=_xhtml2pdf_link_callback,
    )
    if result.err:
        return HttpResponse(f'PDF generation failed: {result.err}', status=500)
    pdf_buffer.seek(0)
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="SW_Qualification_Test_Report.pdf"'
    return response
