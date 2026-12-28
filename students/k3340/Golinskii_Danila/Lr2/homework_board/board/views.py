from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Case, CharField, Count, Max, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import AssignmentForm, RegistrationForm, SubmissionForm
from .models import Assignment, SchoolClass, Subject, Submission


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("board")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Регистрация завершена. Добро пожаловать!")
        return redirect("board")
    return render(request, "register.jinja", {"form": form})


@require_POST
def sign_out(request):
    logout(request)
    return redirect("login")


def with_status(assignments, user):
    # Для ученика считаем только его единственный ответ, для учителя — работы класса.
    answers = Q() if user.can_view_submissions else Q(submissions__student=user)
    return assignments.annotate(
        submission_count=Count("submissions", filter=answers),
        pending_count=Count("submissions", filter=answers & Q(submissions__grade__isnull=True)),
        grade=Max("submissions__grade", filter=Q(submissions__student=user)),
    ).annotate(
        status=Case(
            When(submission_count=0, then=Value("todo")),
            When(pending_count__gt=0, then=Value("pending")),
            default=Value("graded"), output_field=CharField(),
        )
    )


@login_required
@require_GET
def board(request):
    visible = Assignment.objects.visible_to(request.user)
    tasks = with_status(visible, request.user).select_related("subject", "teacher", "school_class")
    stats = {s: tasks.filter(status=s).count() for s in ("todo", "pending", "graded")}
    stats["total"] = sum(stats.values())

    subjects = Subject.objects.filter(pk__in=visible.values("subject"))
    q = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")
    status = request.GET.get("status", "")
    due = request.GET.get("due", "")
    now = timezone.now()
    deadlines = {
        "today": Q(due_at__date=timezone.localdate(now)),
        "week": Q(due_at__range=(now, now + timedelta(days=7))),
        "upcoming": Q(due_at__gte=now),
        "overdue": Q(due_at__lt=now),
    }
    if q:
        tasks = tasks.filter(Q(title__icontains=q) | Q(text__icontains=q))
    if subject:
        if subject in {str(item.pk) for item in subjects}:
            tasks = tasks.filter(subject_id=subject)
        else:
            tasks = tasks.none()
    if status in ("todo", "pending", "graded"):
        tasks = tasks.filter(status=status)
    if due in deadlines:
        tasks = tasks.filter(deadlines[due])

    # Сначала ближайшие сроки, затем уже прошедшие.
    tasks = tasks.order_by(Case(When(due_at__lt=now, then=1), default=0), "due_at", "pk")
    page = Paginator(tasks, 6).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "board.jinja", {
        "page_obj": page, "stats": stats, "subjects": subjects,
        "q": q, "subject": subject, "status": status, "due": due,
        "query_string": params.urlencode(),
    })


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def detail(request, pk):
    user = request.user
    tasks = Assignment.objects.visible_to(user).select_related("teacher", "subject", "school_class")
    if request.method == "POST":
        if user.is_teacher:
            raise PermissionDenied
        # Проверка оценки и сохранение ответа выполняются одной транзакцией.
        tasks = tasks.select_for_update(of=("self",))
    assignment = get_object_or_404(tasks, pk=pk)
    submission = form = None
    submissions = []
    if user.is_teacher:
        if user.can_view_submissions:
            submissions = assignment.submissions.select_related("student")
    else:
        answers = assignment.submissions.filter(student=user)
        if request.method == "POST":
            answers = answers.select_for_update()
        submission = answers.first()
        graded = submission is not None and submission.grade is not None
        if graded and request.method == "POST":
            raise PermissionDenied
        if not graded:
            data = request.POST if request.method == "POST" else None
            form = SubmissionForm(data, instance=submission)
            if request.method == "POST" and form.is_valid():
                answer = form.save(commit=False)
                answer.assignment = assignment
                answer.student = user
                answer.submitted_at = timezone.now()
                answer.save()
                messages.success(request, "Ответ обновлён." if submission else "Ответ отправлен.")
                return redirect("detail", pk=pk)
    return render(request, "detail.jinja", {
        "assignment": assignment, "submission": submission,
        "submissions": submissions, "form": form,
        "can_edit": user.is_teacher and user.has_perm("board.change_assignment"),
    })


@login_required
@require_http_methods(["GET", "POST"])
def assignment_form(request, pk=None):
    user = request.user
    if not user.is_teacher:
        raise PermissionDenied
    assignment = None
    if pk is not None:
        if not user.has_perm("board.change_assignment"):
            raise PermissionDenied
        assignment = get_object_or_404(Assignment.objects.visible_to(user), pk=pk)
    elif not user.can_create_assignment:
        raise PermissionDenied

    form = AssignmentForm(request.POST if request.method == "POST" else None, instance=assignment)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        if not assignment:
            task.teacher = user
        task.save()
        messages.success(request, "Изменения сохранены." if assignment else "Задание создано.")
        return redirect("detail", pk=task.pk)
    return render(request, "assignment_form.jinja", {"form": form, "assignment": assignment})


@login_required
@require_GET
def grades(request):
    if request.user.is_teacher:
        raise PermissionDenied
    submissions = request.user.submissions.select_related("assignment__subject", "assignment__teacher")
    marks = [s.grade for s in submissions if s.grade is not None]
    return render(request, "grades.jinja", {
        "submissions": submissions, "graded_count": len(marks),
        "average": round(sum(marks) / len(marks), 1) if marks else None,
    })


@login_required
@require_GET
def journal(request):
    user = request.user
    if not user.can_view_submissions:
        raise PermissionDenied
    visible = Assignment.objects.visible_to(user)
    classes = list(SchoolClass.objects.all())
    if not user.is_superuser:
        classes = list(SchoolClass.objects.filter(pk__in=visible.values("school_class")))
    class_id = request.GET.get("school_class")
    selected_class = next((c for c in classes if str(c.pk) == class_id), None)
    if class_id and not selected_class:
        raise PermissionDenied
    if classes and not selected_class:
        selected_class = classes[0]

    subjects = list(Subject.objects.filter(pk__in=visible.values("subject")))
    subject_id = request.GET.get("subject")
    selected_subject = next((s for s in subjects if str(s.pk) == subject_id), None)
    tasks = visible.filter(school_class=selected_class).select_related("subject")
    if selected_subject:
        tasks = tasks.filter(subject=selected_subject)
    assignments = list(tasks)
    rows = []
    if selected_class:
        students = get_user_model().objects.filter(
            school_class=selected_class, is_staff=False, is_superuser=False,
        ).order_by("last_name", "first_name", "username")

        # Собираем матрицу в памяти, без запроса к БД для каждой отдельной оценки.
        answers = Submission.objects.filter(
            assignment__in=assignments, student__school_class=selected_class,
        ).select_related("assignment")
        cells = {(s.student_id, s.assignment_id): s for s in answers}
        for student in students:
            rows.append((student, [cells.get((student.pk, task.pk)) for task in assignments]))
    return render(request, "journal.jinja", {
        "classes": classes, "selected_class": selected_class,
        "subjects": subjects, "selected_subject": selected_subject,
        "assignments": assignments, "rows": rows,
    })
