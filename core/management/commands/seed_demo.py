from getpass import getpass
from django.core.management.base import BaseCommand,CommandError
from django.contrib.auth.models import User,Group
from core.models import Student,Subject,Result
class Command(BaseCommand):
    help='Create fictional demonstration accounts, subjects and marks.'
    def handle(self,*args,**options):
        password=getpass('Choose a password for demo accounts (8+ characters): ')
        if len(password)<8:raise CommandError('Password must have at least 8 characters.')
        faculty_group,_=Group.objects.get_or_create(name='Faculty')
        def account(username,first,last,staff=False,superuser=False):
            u,created=User.objects.get_or_create(username=username,defaults={'first_name':first,'last_name':last,'is_staff':staff,'is_superuser':superuser})
            if created:
                u.set_password(password);u.save()
            return u
        account('demo_admin','Demo','Admin',True,True)
        account('demo_faculty','Demo','Faculty').groups.add(faculty_group)
        a,_=Student.objects.get_or_create(roll_number='DEMO001',defaults={'user':account('demo_student1','Asha','Demo'),'department':'Computer Science'})
        b,_=Student.objects.get_or_create(roll_number='DEMO002',defaults={'user':account('demo_student2','Ravi','Demo'),'department':'Electronics'})
        py,_=Subject.objects.get_or_create(code='PY101',defaults={'name':'Python Programming','credits':4})
        db,_=Subject.objects.get_or_create(code='DB101',defaults={'name':'Database Systems','credits':3})
        for s,subject,mark in [(a,py,85),(a,db,76),(b,py,92)]:
            Result.objects.get_or_create(student=s,subject=subject,semester=1,defaults={'marks':mark})
        self.stdout.write(self.style.SUCCESS('Demo ready: demo_admin, demo_faculty, demo_student1, demo_student2. Existing passwords unchanged.'))
