from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Case, IntegerField, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import FilterForm, RegisterForm, TaskForm
from .models import Task

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        messages.success(request, "Account created. Welcome!")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    tasks = request.user.tasks.all()
    total = tasks.count()
    done = tasks.filter(status="Completed").count()
    open_tasks = tasks.exclude(status="Completed")
    cards = [
        ("Total tasks", total, ""),
        ("Pending", tasks.filter(status="Pending").count(), "Pending"),
        ("In progress", tasks.filter(status="In Progress").count(), "In Progress"),
        ("Completed", done, "Completed"),
        ("Overdue", open_tasks.filter(due_date__lt=timezone.localdate()).count(), "Overdue"),
    ]
    return render(request, "app/dashboard.html", {
        "cards": cards, "percent": round(done * 100 / total) if total else 0,
        "upcoming": open_tasks.order_by("due_date")[:5]})

@login_required
def task_list(request):
    tasks = request.user.tasks.all()
    form = FilterForm(request.GET)
    form.is_valid()  # invalid values are left out of cleaned_data
    data = form.cleaned_data
    if data.get("q"):
        tasks = tasks.filter(title__icontains=data["q"])
    if data.get("status") == "Overdue":
        tasks = tasks.exclude(status="Completed").filter(due_date__lt=timezone.localdate())
    elif data.get("status"):
        tasks = tasks.filter(status=data["status"])
    if data.get("due_from"):
        tasks = tasks.filter(due_date__gte=data["due_from"])
    if data.get("due_to"):
        tasks = tasks.filter(due_date__lte=data["due_to"])
    sort = data.get("sort") or "due_date"
    if sort == "priority":
        tasks = tasks.order_by(Case(
            When(priority="High", then=Value(1)), When(priority="Medium", then=Value(2)),
            default=Value(3), output_field=IntegerField()), "due_date")
    else:
        tasks = tasks.order_by(sort)
    return render(request, "app/task_list.html", {"tasks": tasks, "form": form})

@login_required
def task_form(request, pk=None):
    # Filtering by user means other people's tasks return 404.
    task = get_object_or_404(Task, pk=pk, user=request.user) if pk else Task(user=request.user)
    form = TaskForm(request.POST or None, instance=task)
    if form.is_valid():
        form.save()
        messages.success(request, "Task updated." if pk else "Task added.")
        return redirect("task_list")
    return render(request, "app/task_form.html", {"form": form, "editing": bool(pk)})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("task_list")
    return render(request, "app/task_confirm_delete.html", {"task": task})

@require_POST
@login_required
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.status = "Completed"
    task.save()
    messages.success(request, "Task completed.")
    return redirect("task_list")
