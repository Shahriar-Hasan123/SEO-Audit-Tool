from django.shortcuts import render, redirect, get_object_or_404
from .forms import URLSubmitForm
from .models import Audit
from .services.renderer import fetch_rendered_html
from .services.analyzer import run_seo_analysis
from .services.lighthouse import run_lighthouse_audit
from django.core.paginator import Paginator
from django.http import HttpResponse
from .services.pdf_generator import generate_pdf_report
from django.views.decorators.http import require_POST

def home(request):
    if request.method == "POST":
        form = URLSubmitForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data["url"]
            audit = Audit.objects.create(url=url)

            html, error = fetch_rendered_html(url)
            if html:
                audit.html_content = html
                audit.seo_results, audit.link_data = run_seo_analysis(html, url)
                
                scores, lh_error = run_lighthouse_audit(url)
                if scores:
                    audit.lighthouse_scores = scores
                else:
                    audit.lighthouse_error = lh_error
                audit.status = Audit.STATUS_COMPLETED
            else:
                audit.fetch_error = error
                audit.status = Audit.STATUS_FAILED
            audit.save()

            return redirect("audits:results", audit_id=audit.id)
    else:
        form = URLSubmitForm()
    return render(request, "audits/home.html", {"form": form})


def results(request, audit_id):
    audit = get_object_or_404(Audit, id=audit_id)
    return render(request, "audits/results.html", {"audit": audit})

def history(request):
    audits_list = Audit.objects.all().order_by("-created_at")
    paginator = Paginator(audits_list, 10)  # 10 audits per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "audits/history.html", {"page_obj": page_obj})

def download_pdf(request, audit_id):
    audit = get_object_or_404(Audit, id=audit_id)

    if audit.status != Audit.STATUS_COMPLETED:
        return HttpResponse("Cannot generate a report for an incomplete audit.", status=400)

    pdf_bytes = generate_pdf_report(audit)

    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="seo-audit-{audit.id}.pdf"'
    return response

@require_POST
def delete_audit(request, audit_id):
    audit = get_object_or_404(Audit, id=audit_id)
    audit.delete()
    return redirect("audits:history")
