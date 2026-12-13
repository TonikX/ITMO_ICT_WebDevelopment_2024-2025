from django.db import models
class Driver(models.Model):
 full_name=models.CharField("ФИО водителя",max_length=160)
 passport_number=models.CharField("Номер паспорта",max_length=20,unique=True)
 date_of_birth=models.DateField("Дата рождения")
 phone=models.CharField("Телефон",max_length=30,blank=True)
 def __str__(self): return self.full_name
class DrivingLicense(models.Model):
 driver=models.OneToOneField(Driver,on_delete=models.CASCADE,related_name="license",verbose_name="Водитель")
 number=models.CharField("Номер удостоверения",max_length=24,unique=True)
 issued_at=models.DateField("Дата выдачи")
 expires_at=models.DateField("Действительно до")
 categories=models.CharField("Категории",max_length=30,default="B")
 def __str__(self): return f"{self.number} — {self.driver.full_name}"
class Car(models.Model):
 make=models.CharField("Марка",max_length=60)
 model=models.CharField("Модель",max_length=60)
 color=models.CharField("Цвет",max_length=40)
 registration_number=models.CharField("Госномер",max_length=16,unique=True)
 owners=models.ManyToManyField(Driver,through="Ownership",related_name="cars",verbose_name="Владельцы")
 def __str__(self): return f"{self.make} {self.model} ({self.registration_number})"
class Ownership(models.Model):
 driver=models.ForeignKey(Driver,on_delete=models.CASCADE,related_name="ownerships",verbose_name="Владелец")
 car=models.ForeignKey(Car,on_delete=models.CASCADE,related_name="ownerships",verbose_name="Автомобиль")
 started_at=models.DateField("Дата начала владения")
 ended_at=models.DateField("Дата окончания владения",null=True,blank=True)
 contract_number=models.CharField("Номер договора",max_length=30,blank=True)
 class Meta:
  ordering=["-started_at"]
  constraints=[models.UniqueConstraint(fields=["driver","car","started_at"],name="unique_car_ownership_period")]
 def __str__(self): return f"{self.driver} — {self.car} с {self.started_at}"
