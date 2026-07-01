from django.db import models


class Audit(models.Model):
    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
    ]

    url = models.URLField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    html_content = models.TextField(blank=True, null=True)
    seo_results = models.JSONField(blank=True, null=True)
    link_data = models.JSONField(blank=True, null=True)
    lighthouse_scores = models.JSONField(blank=True, null=True)
    lighthouse_error = models.CharField(max_length=500, blank=True, null=True)
    fetch_error = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return f"{self.url} ({self.status})"