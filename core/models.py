from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=30, unique=True)
    department = models.CharField(max_length=100)
    def __str__(self):
        return f'{self.roll_number} - {self.user.get_full_name() or self.user.username}'

class Subject(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    credits = models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1),MaxValueValidator(10)])
    def __str__(self):
        return f'{self.code} - {self.name}'

class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT)
    semester = models.PositiveSmallIntegerField(validators=[MinValueValidator(1),MaxValueValidator(8)])
    marks = models.PositiveSmallIntegerField(validators=[MinValueValidator(0),MaxValueValidator(100)])
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student','subject','semester'],name='one_result_per_subject_semester'),
            models.CheckConstraint(condition=models.Q(marks__gte=0,marks__lte=100),name='marks_valid'),
            models.CheckConstraint(condition=models.Q(semester__gte=1,semester__lte=8),name='semester_valid'),
        ]
        ordering=['semester','subject__code']
    @property
    def grade(self):
        return next(letter for cutoff,letter,_ in GRADES if self.marks >= cutoff)
    @property
    def grade_point(self):
        return next(point for cutoff,_,point in GRADES if self.marks >= cutoff)

GRADES=[(90,'O',10),(80,'A+',9),(70,'A',8),(60,'B+',7),(50,'B',6),(40,'C',5),(0,'F',0)]

def calculate_cgpa(results):
    records=list(results)
    credits=sum(r.subject.credits for r in records)
    return round(sum(r.grade_point*r.subject.credits for r in records)/credits,2) if credits else None
