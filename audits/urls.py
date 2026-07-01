from django.urls import path
from . import views

app_name = "audits"

urlpatterns = [
    path("", views.home, name="home"),
    path("audit/<int:audit_id>/", views.results, name="results"),
    path("history/", views.history, name="history"),

]