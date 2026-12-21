from django.conf import settings
from django.db import models
from django.utils import timezone

class Task(models.Model):
    PRIORITIES = [("High", "High"), ("Medium", "Medium"), ("Low", "Low")]
    STATUSES = [(s, s) for s in ("Pending", "In Progress", "Completed")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    priority = models.CharField(max_length=6, choices=PRIORITIES, default="Medium")
    status = models.CharField(max_length=11, choices=STATUSES, default="Pending")
    completed_at = models.DateTimeField(null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.status != "Completed":
            self.completed_at = None
        elif not self.completed_at:
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        return self.status != "Completed" and self.due_date < timezone.localdate()

    def __str__(self):
        return self.title
