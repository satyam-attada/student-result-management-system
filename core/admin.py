from django.contrib import admin
from .models import Student, Subject, Result
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display=('roll_number','user','department')
    search_fields=('roll_number','user__username','user__first_name','user__last_name')
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display=('code','name','credits')
    search_fields=('code','name')
@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display=('student','subject','semester','marks','grade')
    list_filter=('semester','subject')
    search_fields=('student__roll_number','subject__code')
