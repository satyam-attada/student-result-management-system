from django.urls import path
from . import views
urlpatterns=[
 path('',views.dashboard,name='dashboard'),
 path('students/<int:pk>/',views.student_detail,name='student'),
 path('students/<int:pk>/pdf/',views.pdf_report,name='report'),
 path('marks/add/',views.result_edit,name='add_result'),
 path('marks/<int:pk>/edit/',views.result_edit,name='edit_result'),
 path('marks/upload/',views.upload_csv,name='upload_csv'),
]
