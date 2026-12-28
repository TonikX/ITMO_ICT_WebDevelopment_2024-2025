from datetime import timedelta
from html import unescape
from urllib.parse import urlencode

from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import AssignmentForm, RegistrationForm, SubmissionForm
from .models import Assignment, SchoolClass, Subject, Submission, User


class BoardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.group = SchoolClass.objects.create(name="9А")
        cls.other_group = SchoolClass.objects.create(name="9Б")
        cls.subject = Subject.objects.create(name="Математика")
        cls.teacher = User.objects.create_user(username="teacher", is_staff=True)
        cls.teacher.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="board",
            codename__in=["view_assignment", "add_assignment", "change_assignment",
                          "view_submission", "change_submission"],
        ))
        cls.pupil = User.objects.create_user(username="pupil", school_class=cls.group)
        cls.other = User.objects.create_user(username="other", school_class=cls.other_group)
        cls.now = timezone.now()
        cls.task = Assignment.objects.create(
            title="Уравнения", text="Найдите корни многочлена",
            school_class=cls.group, subject=cls.subject, teacher=cls.teacher,
            issued_at=cls.now - timedelta(days=2), due_at=cls.now + timedelta(days=1),
        )
        cls.detail = reverse("detail", args=[cls.task.pk])
        cls.registration = {
            "username": "new_student", "first_name": "Илья", "last_name": "Соколов",
            "school_class": cls.group.pk, "password1": "Example_2947!x", "password2": "Example_2947!x",
        }
        cls.task_data = {
            "title": "Системы", "text": "Решите систему", "penalties": "Без штрафов",
            "subject": cls.subject.pk, "school_class": cls.group.pk,
            "issued_at": "2024-01-01T10:00", "due_at": "2024-01-10T18:00",
        }

    def test_period_validation(self):
        self.task.due_at = self.task.issued_at
        with self.assertRaises(ValidationError):
            self.task.full_clean()
        form = AssignmentForm({**self.task_data, "due_at": "2023-12-01T10:00"})
        self.assertIn("due_at", form.errors)
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.task.save()

    def test_grade_and_duplicate_constraints(self):
        answer = Submission.objects.create(student=self.pupil, assignment=self.task, text="Ответ")
        for value in (0, 6):
            answer.grade = value
            with self.assertRaises(ValidationError):
                answer.full_clean()
            with self.assertRaises(IntegrityError), transaction.atomic():
                answer.save()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Submission.objects.create(student=self.pupil, assignment=self.task, text="Другой ответ")

    def test_wrong_class_or_premature_submission(self):
        answer = Submission(student=self.other, assignment=self.task, text="Решение")
        with self.assertRaises(ValidationError):
            answer.full_clean()
        answer.student = self.pupil
        answer.submitted_at = self.task.issued_at - timedelta(seconds=1)
        with self.assertRaises(ValidationError):
            answer.full_clean()

    def test_registration_login_and_logout(self):
        form = RegistrationForm({**self.registration, "school_class": "", "password2": "не совпадает"})
        self.assertIn("school_class", form.errors)
        self.assertIn("password2", form.errors)
        response = self.client.post(reverse("register"), {
            **self.registration, "is_superuser": "on", "is_staff": "on",
        })
        self.assertRedirects(response, reverse("board"))
        user = User.objects.get(username="new_student")
        self.assertFalse(user.is_teacher)
        self.assertEqual(user.school_class, self.group)
        self.assertTrue(user.check_password(self.registration["password1"]))
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertRedirects(self.client.get(self.detail), reverse("login") + "?next=" + self.detail)
        credentials = {"username": "new_student", "next": self.detail}
        invalid = self.client.post(reverse("login"), {**credentials, "password": "ошибка"})
        self.assertEqual(invalid.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        valid = self.client.post(reverse("login"), {
            **credentials, "password": self.registration["password1"],
        })
        self.assertRedirects(valid, self.detail)

    def test_csrf_required_for_submission(self):
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.pupil)
        self.assertContains(browser.get(self.detail), 'name="csrfmiddlewaretoken"')
        self.assertEqual(browser.post(self.detail, {"text": "Без токена"}).status_code, 403)

    def test_class_and_publication_visibility(self):
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(reverse("board")), self.task.title)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.assertEqual(self.client.post(self.detail, {"text": "Чужая работа"}).status_code, 404)
        self.task.issued_at = self.now + timedelta(hours=1)
        self.task.save()
        self.client.force_login(self.pupil)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.assertEqual(self.client.post(self.detail, {"text": "Рано"}).status_code, 404)
        self.assertFalse(Submission.objects.exists())

    def test_students_cannot_access_teacher_views(self):
        self.client.force_login(self.pupil)
        # Журнал доступен только для чтения. POST отклоняется ещё до проверки роли.
        journal = reverse("journal")
        self.assertEqual(self.client.get(journal).status_code, 403)
        refused = self.client.post(journal, self.task_data)
        self.assertEqual(refused.status_code, 405)
        self.assertEqual(refused["Allow"], "GET")
        for url in (reverse("assignment_create"), reverse("assignment_edit", args=[self.task.pk])):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, self.task_data).status_code, 403)
        self.assertNotContains(self.client.get(reverse("board")), "Добавить задание")
        self.assertEqual(Assignment.objects.count(), 1)

    def test_empty_and_repeated_late_submission(self):
        self.client.force_login(self.pupil)
        self.assertFalse(SubmissionForm({"text": "   "}).is_valid())
        self.assertEqual(self.client.post(self.detail, {"text": "   "}).status_code, 200)
        self.assertFalse(Submission.objects.exists())
        self.task.due_at = self.now - timedelta(hours=1)
        self.task.save()
        self.client.post(self.detail, {"text": "Черновик", "grade": 5, "student": self.other.pk})
        answer = Submission.objects.get()
        self.assertEqual(answer.student, self.pupil)
        self.assertIsNone(answer.grade)
        self.assertTrue(answer.is_late)
        self.assertContains(self.client.get(self.detail), "Сдано с опозданием")
        self.client.post(self.detail, {"text": "Исправлено"})
        updated = Submission.objects.get()
        self.assertEqual(updated.pk, answer.pk)
        self.assertEqual(updated.text, "Исправлено")
        self.assertGreater(updated.submitted_at, answer.submitted_at)

    def test_teacher_creates_and_edits_own_assignments(self):
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(reverse("board")), "Добавить задание")
        self.assertEqual(self.client.get(reverse("assignment_create")).status_code, 200)
        created = self.client.post(reverse("assignment_create"), {
            **self.task_data, "teacher": self.other.pk,
        })
        task = Assignment.objects.get(title="Системы")
        self.assertRedirects(created, reverse("detail", args=[task.pk]))
        self.assertEqual(task.teacher, self.teacher)
        edit = reverse("assignment_edit", args=[task.pk])
        self.assertEqual(self.client.get(edit).status_code, 200)
        self.client.post(edit, {**self.task_data, "title": "Системы уравнений"})
        task.refresh_from_db()
        self.assertEqual(task.title, "Системы уравнений")
        self.assertEqual(self.client.post(self.detail, {"text": "Ответ"}).status_code, 403)
        self.assertFalse(Submission.objects.exists())

    def test_staff_without_permissions_and_other_teacher(self):
        teacher = User.objects.create_user(username="second", is_staff=True)
        self.client.force_login(teacher)
        self.assertEqual(self.client.get(reverse("journal")).status_code, 403)
        self.assertEqual(self.client.post(reverse("assignment_create"), self.task_data).status_code, 403)
        teacher.user_permissions.set(self.teacher.user_permissions.all())
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        edit = reverse("assignment_edit", args=[self.task.pk])
        self.assertEqual(self.client.post(edit, self.task_data).status_code, 404)
        answer = Submission.objects.create(student=self.pupil, assignment=self.task, text="Ответ")
        self.client.post(reverse("admin:board_submission_change", args=[answer.pk]), {"grade": 5})
        answer.refresh_from_db()
        self.assertIsNone(answer.grade)

    def test_search_filters_and_pagination(self):
        self.client.force_login(self.pupil)
        for n in range(7):
            Assignment.objects.create(
                title=f"Задача {n}", text="Пример", teacher=self.teacher,
                subject=self.subject, school_class=self.group, issued_at=self.now,
                due_at=self.now + timedelta(days=2, hours=n),
            )
        board = reverse("board")
        filters = {"q": "Задача", "subject": self.subject.pk, "due": "week", "status": "todo"}
        response = self.client.get(board, filters)
        self.assertContains(response, "Задача 0")
        self.assertNotContains(response, "Задача 6")
        self.assertIn(urlencode(filters) + "&page=2", unescape(response.content.decode()))
        second = self.client.get(board, {**filters, "page": 2})
        self.assertContains(second, "Задача 6")
        self.assertNotContains(second, self.task.title)
        self.assertContains(self.client.get(board, {"q": "многочлена"}), self.task.title)
        self.assertNotContains(self.client.get(board, {"due": "overdue"}), self.task.title)
        self.assertNotContains(self.client.get(board, {"subject": 999999}), self.task.title)
        answer = Submission.objects.create(student=self.pupil, assignment=self.task, text="Готово")
        self.assertContains(self.client.get(board, {"status": "pending"}), self.task.title)
        self.assertNotContains(self.client.get(board, {"status": "todo"}), self.task.title)
        answer.grade = 4
        answer.save()
        self.assertContains(self.client.get(board, {"status": "graded"}), self.task.title)

    def test_journal_filters_and_superuser_access(self):
        admin = User.objects.create_superuser(username="admin")
        self.client.force_login(admin)
        subject = Subject.objects.create(name="Физика")
        Assignment.objects.create(
            title="Инерция", subject=subject, teacher=self.teacher, school_class=self.group,
            text="Задача", due_at=self.now + timedelta(days=2),
        )
        journal = reverse("journal")
        page = self.client.get(journal, {"school_class": self.group.pk, "subject": subject.pk})
        self.assertContains(page, "Инерция")
        self.assertNotContains(page, self.task.title)
        page = self.client.get(journal, {"school_class": self.other_group.pk})
        self.assertNotContains(page, self.task.title)
        self.assertContains(page, self.other.full_name)

    def test_full_workflow_through_django_admin(self):
        # Два независимых сеанса. Второй ученик класса оставляет работу несданной.
        self.client.post(reverse("register"), self.registration)
        self.assertRedirects(self.client.post(self.detail, {"text": "Корни 3 и 4"}), self.detail)
        answer = Submission.objects.get()
        staff = Client()
        staff.force_login(self.teacher)
        change = reverse("admin:board_submission_change", args=[answer.pk])
        self.assertContains(staff.get(self.detail), change)
        self.assertContains(staff.get(change), "Корни 3 и 4")
        self.assertContains(staff.get(reverse("journal")), "На проверке")
        self.assertEqual(staff.post(change, {"grade": 6, "_save": "Сохранить"}).status_code, 200)
        answer.refresh_from_db()
        self.assertIsNone(answer.grade)
        response = staff.post(change, {"grade": 5, "text": "Замена", "_save": "Сохранить"})
        self.assertEqual(response.status_code, 302)
        answer.refresh_from_db()
        self.assertEqual(answer.grade, 5)
        self.assertEqual(answer.text, "Корни 3 и 4")
        journal = staff.get(reverse("journal"))
        self.assertContains(journal, "Илья Соколов, Уравнения, 5")
        self.assertContains(journal, "Не сдано")
        self.assertContains(self.client.get(reverse("grades")), "5,0")
        self.assertEqual(self.client.get(reverse("journal")).status_code, 403)
        self.assertEqual(self.client.post(self.detail, {"text": "Правка"}).status_code, 403)
        self.client.force_login(self.pupil)
        self.assertNotContains(self.client.get(self.detail), "Корни 3 и 4")
        self.assertNotContains(self.client.get(reverse("grades")), self.task.title)
        self.client.post(change, {"grade": 1})
        answer.refresh_from_db()
        self.assertEqual(answer.grade, 5)
        self.assertEqual(answer.text, "Корни 3 и 4")
