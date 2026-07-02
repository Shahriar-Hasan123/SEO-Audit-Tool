from django.urls import path
from . import views

app_name = "audits"

urlpatterns = [
    path("", views.home, name="home"),
    path("audit/<int:audit_id>/", views.results, name="results"),
    path("audit/<int:audit_id>/pdf/", views.download_pdf, name="download_pdf"),
    path("audit/<int:audit_id>/delete/", views.delete_audit, name="delete_audit"),
    path("history/", views.history, name="history"),
]