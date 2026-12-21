from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Task

class WorkflowTests(TestCase):
    def test_full_workflow(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        for url in ("/login/", "/register/"):
            self.assertEqual(self.client.get(url).status_code, 200)
        pw = "Str0ng-pass-2026"
        self.client.post("/register/", {"username": "jaya", "password1": pw, "password2": pw})
        today = timezone.localdate()
        data = {"title": "Report", "start_date": today - timedelta(5), "due_date": today - timedelta(1),
                "priority": "High", "status": "Pending"}
        self.client.post("/tasks/add/", data)
        task = Task.objects.get()
        for url in ("/", "/tasks/", "/tasks/add/", f"/tasks/{task.pk}/edit/", f"/tasks/{task.pk}/delete/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        for query in ("q=rep", "status=Overdue", "sort=priority", "due_from=bad"):
            self.assertContains(self.client.get("/tasks/?" + query), "Report")
        self.assertNotContains(self.client.get("/tasks/?status=Completed"), "Report")
        self.client.post(f"/tasks/{task.pk}/edit/", {**data, "title": "Final report"})
        self.client.post(f"/tasks/{task.pk}/complete/")
        task.refresh_from_db()
        self.assertEqual((task.title, task.status), ("Final report", "Completed"))
        self.assertIsNotNone(task.completed_at)
        bad = self.client.post("/tasks/add/", {**data, "due_date": today - timedelta(9)})
        self.assertContains(bad, "cannot be before")

        # Another user cannot see or change the task.
        self.client.post(reverse("logout"))
        self.client.force_login(User.objects.create_user("other", password=pw))
        self.assertNotContains(self.client.get("/tasks/"), "Final report")
        for action in ("edit", "delete", "complete"):
            self.assertEqual(self.client.post(f"/tasks/{task.pk}/{action}/").status_code, 404)

        self.client.force_login(User.objects.get(username="jaya"))
        self.client.post(f"/tasks/{task.pk}/delete/")
        self.assertFalse(Task.objects.exists())
