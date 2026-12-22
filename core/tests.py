from django.test import TestCase
from django.contrib.auth.models import User,Group
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Student,Subject,Result,calculate_cgpa
class ResultTests(TestCase):
    def setUp(self):
        self.faculty=User.objects.create_user('faculty',password='testpass123')
        self.faculty.groups.add(Group.objects.create(name='Faculty'))
        self.user=User.objects.create_user('student',password='testpass123')
        self.student=Student.objects.create(user=self.user,roll_number='A1',department='ECE')
        self.other=Student.objects.create(user=User.objects.create_user('other'),roll_number='A2',department='ECE')
        self.subject=Subject.objects.create(code='PY',name='Python',credits=3)
        Result.objects.create(student=self.student,subject=self.subject,semester=1,marks=85)
    def test_student_privacy_and_pdf(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('student',args=[self.student.pk])).status_code,200)
        self.assertEqual(self.client.get(reverse('student',args=[self.other.pk])).status_code,403)
        self.assertEqual(self.client.get(reverse('upload_csv')).status_code,403)
        self.assertEqual(self.client.get(reverse('report',args=[self.other.pk])).status_code,403)
        self.assertTrue(self.client.get(reverse('report',args=[self.student.pk])).content.startswith(b'%PDF'))
    def test_cgpa(self):
        self.assertEqual(calculate_cgpa(self.student.results.all()),9)
    def test_faculty_upload_and_rollback(self):
        self.client.force_login(self.faculty)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code,200)
        data=b'roll_number,subject_code,semester,marks\nA1,PY,1,91\nA2,PY,1,70\n'
        self.assertEqual(self.client.post(reverse('upload_csv'),{'file':SimpleUploadedFile('marks.csv',data)}).status_code,302)
        self.assertEqual(Result.objects.get(student=self.student).marks,91)
        bad=b'roll_number,subject_code,semester,marks\nA1,PY,1,62\nA2,PY,1,110\n'
        self.assertEqual(self.client.post(reverse('upload_csv'),{'file':SimpleUploadedFile('bad.csv',bad)}).status_code,200)
        self.assertEqual(Result.objects.get(student=self.student).marks,91)
    def test_add_marks(self):
        self.client.force_login(self.faculty)
        self.assertEqual(self.client.post(reverse('add_result'),{'student':self.other.pk,'subject':self.subject.pk,'semester':1,'marks':80}).status_code,302)
        self.assertTrue(Result.objects.filter(student=self.other,marks=80).exists())
