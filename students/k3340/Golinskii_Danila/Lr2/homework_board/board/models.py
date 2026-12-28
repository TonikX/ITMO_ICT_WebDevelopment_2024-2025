from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class SchoolClass(models.Model):
    name = models.CharField("Класс", max_length=20, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "класс"
        verbose_name_plural = "классы"

    def __str__(self):
        return self.name


class User(AbstractUser):
    school_class = models.ForeignKey(
        SchoolClass, verbose_name="Класс", related_name="students",
        on_delete=models.PROTECT, blank=True, null=True,
    )

    @property
    def full_name(self):
        return self.get_full_name() or self.username

    @property
    def initials(self):
        return (self.first_name[:1] + self.last_name[:1] or self.username[:1]).upper()

    @property
    def is_teacher(self):
        return self.is_staff or self.is_superuser

    @property
    def can_create_assignment(self):
        return self.is_teacher and self.has_perm("board.add_assignment")

    @property
    def can_view_submissions(self):
        return self.is_teacher and (
            self.has_perm("board.view_submission") or self.has_perm("board.change_submission")
        )

    def __str__(self):
        return self.full_name


class Subject(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "предмет"
        verbose_name_plural = "предметы"

    def __str__(self):
        return self.name


class AssignmentQuerySet(models.QuerySet):
    def visible_to(self, user):
        if user.is_superuser:
            return self
        if user.is_staff:
            return self.filter(teacher=user)
        return self.filter(school_class=user.school_class, issued_at__lte=timezone.now())


class Assignment(models.Model):
    title = models.CharField("Название задания", max_length=160)
    subject = models.ForeignKey(Subject, verbose_name="Предмет", on_delete=models.PROTECT)
    school_class = models.ForeignKey(SchoolClass, verbose_name="Класс", on_delete=models.PROTECT)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Преподаватель",
        related_name="assignments", on_delete=models.PROTECT,
        limit_choices_to=Q(is_staff=True) | Q(is_superuser=True),
    )
    issued_at = models.DateTimeField("Дата выдачи", default=timezone.now)
    due_at = models.DateTimeField("Срок сдачи")
    text = models.TextField("Текст задания")
    penalties = models.TextField("Условия и штрафы", default="Без штрафов")
    objects = AssignmentQuerySet.as_manager()

    class Meta:
        ordering = ["due_at", "pk"]
        verbose_name = "задание"
        verbose_name_plural = "задания"
        constraints = [
            models.CheckConstraint(check=Q(due_at__gt=F("issued_at")), name="positive_period"),
        ]

    def clean(self):
        if self.due_at and self.issued_at and self.due_at <= self.issued_at:
            raise ValidationError({"due_at": "Срок сдачи должен быть позже даты выдачи."})
        if self.pk and self.submissions.exists():
            original = Assignment.objects.get(pk=self.pk)
            if self.school_class_id != original.school_class_id:
                raise ValidationError({"school_class": "После первой сдачи нельзя менять класс."})
            if self.issued_at and self.submissions.filter(submitted_at__lt=self.issued_at).exists():
                raise ValidationError({"issued_at": "Дата выдачи позже первой сдачи."})

    @property
    def duration(self):
        span = self.due_at - self.issued_at
        hours, seconds = divmod(span.seconds, 3600)
        parts = [(span.days, "дн."), (hours, "ч."), (seconds // 60, "мин.")]
        return " ".join(f"{n} {unit}" for n, unit in parts if n) or "Меньше минуты"

    @property
    def is_overdue(self):
        return self.due_at < timezone.now()

    def __str__(self):
        return f"{self.school_class} · {self.subject} · {self.title}"


class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment, verbose_name="Задание", related_name="submissions", on_delete=models.CASCADE,
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Ученик", related_name="submissions",
        on_delete=models.PROTECT, limit_choices_to={"is_staff": False, "is_superuser": False},
    )
    text = models.TextField("Текст ответа")
    submitted_at = models.DateTimeField("Время сдачи", default=timezone.now)
    grade = models.PositiveSmallIntegerField(
        "Оценка", validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True,
    )

    class Meta:
        ordering = ["-submitted_at", "-pk"]
        verbose_name = "ответ"
        verbose_name_plural = "ответы учеников"
        constraints = [
            models.UniqueConstraint(fields=["student", "assignment"], name="one_answer_per_task"),
            models.CheckConstraint(
                check=Q(grade__isnull=True) | Q(grade__range=(1, 5)), name="valid_grade",
            ),
            models.CheckConstraint(check=~Q(text=""), name="nonempty_answer"),
        ]

    def clean(self):
        if not self.text.strip():
            raise ValidationError({"text": "Введите текст ответа."})
        if self.student_id and self.assignment_id:
            if self.student.is_teacher or self.student.school_class_id != self.assignment.school_class_id:
                raise ValidationError("Ответ может дать только ученик класса, которому выдано задание.")
            if self.submitted_at and self.submitted_at < self.assignment.issued_at:
                raise ValidationError("Ответ нельзя отправить до выдачи задания.")

    @property
    def is_late(self):
        return self.submitted_at > self.assignment.due_at

    def __str__(self):
        return f"{self.student} · {self.assignment.title}"
