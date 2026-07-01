from django.shortcuts import render, redirect, get_object_or_404
from .forms import URLSubmitForm
from .models import Audit


def home(request):
    if request.method == "POST":
        form = URLSubmitForm(request.POST)
        if form.is_valid():
            audit = Audit.objects.create(url=form.cleaned_data["url"])
            return redirect("audits:results", audit_id=audit.id)
    else:
        form = URLSubmitForm()
    return render(request, "audits/home.html", {"form": form})


def results(request, audit_id):
    audit = get_object_or_404(Audit, id=audit_id)
    # Real SEO check results get wired in over the next several features.
    return render(request, "audits/results.html", {"audit": audit})