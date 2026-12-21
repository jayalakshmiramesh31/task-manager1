from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Task

def style(form):
    for field in form.fields.values():
        select = isinstance(field.widget, forms.Select)
        field.widget.attrs["class"] = "form-select" if select else "form-control"

class RegisterForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "start_date", "due_date", "priority", "status"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "start_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)

    def clean(self):
        data = super().clean()
        start, due = data.get("start_date"), data.get("due_date")
        if start and due and due < start:
            self.add_error("due_date", "Due date cannot be before the start date.")
        return data

class FilterForm(forms.Form):
    q = forms.CharField(required=False, label="Search title")
    status = forms.ChoiceField(required=False, choices=[("", "All")] + Task.STATUSES + [("Overdue", "Overdue")])
    due_from = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    due_to = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    sort = forms.ChoiceField(required=False, label="Sort by", choices=[
        ("due_date", "Due date (earliest)"), ("-due_date", "Due date (latest)"),
        ("priority", "Priority"), ("title", "Title"), ("-created_at", "Newest")])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)
