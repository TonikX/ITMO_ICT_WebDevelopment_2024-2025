from django.db import models
from datetime import date


class Person(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField()

    class Meta:
        verbose_name = 'Персона'
        verbose_name_plural = 'Персоны'

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class DriverClass(models.Model):
    class_name = models.CharField(max_length=50)
    base_salary = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Класс водителя'
        verbose_name_plural = 'Классы водителей'

    def __str__(self):
        return self.class_name


class Driver(models.Model):
    EXPERIENCE_BONUS = 500

    person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name='driver_records',
    )
    driver_class = models.ForeignKey(
        DriverClass,
        on_delete=models.PROTECT,
        related_name='drivers',
    )
    hire_date = models.DateField()
    termination_date = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Трудовая запись водителя'
        verbose_name_plural = 'Трудовые записи водителей'

    def __str__(self):
        return str(self.person)

    def experience_years_on(self, on_date=None):
        end = self.termination_date or on_date or date.today()
        days = (end - self.hire_date).days
        return max(days // 365, 0)

    def age_on(self, on_date=None):
        today = on_date or date.today()
        b = self.person.birth_date
        if b > today:
            return 0
        return today.year - b.year - ((today.month, today.day) < (b.month, b.day))

    @property
    def experience_years(self):
        end = self.termination_date or date.today()
        days = (end - self.hire_date).days
        return max(days // 365, 0)

    @property
    def salary(self):
        return self.driver_class.base_salary + self.experience_years * self.EXPERIENCE_BONUS

    @property
    def age(self):
        today = date.today()
        b = self.person.birth_date
        if b > today:
            return 0
        return today.year - b.year - ((today.month, today.day) < (b.month, b.day))


class DriverDowntime(models.Model):
    driver = models.ForeignKey(
        'people.Driver',
        on_delete=models.CASCADE,
        related_name='downtimes',
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField(blank=True, null=True)
    reason = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Простой водителя'
        verbose_name_plural = 'Простои водителей'

    def __str__(self):
        return f"{self.driver}: {self.reason}"