from django.db import models
class Profession(models.Model):
 title=models.CharField("Название профессии",max_length=120,unique=True)
 description=models.TextField("Описание",blank=True)
 def __str__(self): return self.title
class Skill(models.Model):
 title=models.CharField("Название умения",max_length=120,unique=True)
 def __str__(self): return self.title
class Warrior(models.Model):
 RACE_CHOICES=[("human","Человек"),("elf","Эльф"),("dwarf","Дворф"),("orc","Орк")]
 name=models.CharField("Имя",max_length=120)
 race=models.CharField("Раса",max_length=20,choices=RACE_CHOICES)
 level=models.PositiveIntegerField("Уровень",default=0)
 profession=models.ForeignKey(Profession,on_delete=models.SET_NULL,null=True,blank=True,related_name="warriors",verbose_name="Профессия")
 skills=models.ManyToManyField(Skill,through="SkillOfWarrior",related_name="warriors",verbose_name="Умения")
 def __str__(self): return self.name
class SkillOfWarrior(models.Model):
 skill=models.ForeignKey(Skill,on_delete=models.CASCADE,related_name="warrior_skills")
 warrior=models.ForeignKey(Warrior,on_delete=models.CASCADE,related_name="warrior_skills")
 level=models.PositiveSmallIntegerField("Уровень владения навыком",default=1)
 class Meta: constraints=[models.UniqueConstraint(fields=["skill","warrior"],name="unique_skill_per_warrior")]
 def __str__(self): return f"{self.warrior} — {self.skill} ({self.level})"
