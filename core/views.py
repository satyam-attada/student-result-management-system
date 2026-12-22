import csv, io
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape
from .models import Student, Subject, Result, calculate_cgpa
from .forms import ResultForm,CSVForm

def can_manage(user):
    return user.is_superuser or user.groups.filter(name='Faculty').exists()

def permitted_student(user,pk):
    student=get_object_or_404(Student,pk=pk)
    if not can_manage(user) and student.user_id!=user.id:
        raise PermissionDenied
    return student

@login_required
def dashboard(request):
    if can_manage(request.user):
        q=request.GET.get('q','').strip()
        students=Student.objects.select_related('user').all().order_by('roll_number')
        if q:
            from django.db.models import Q
            students=students.filter(Q(roll_number__icontains=q)|Q(user__first_name__icontains=q)|Q(user__last_name__icontains=q))
        return render(request,'faculty.html',{'students':students,'q':q,'student_count':Student.objects.count(),'subject_count':Subject.objects.count(),'result_count':Result.objects.count()})
    student=get_object_or_404(Student,user=request.user)
    return redirect('student',pk=student.pk)

@login_required
def student_detail(request,pk):
    student=permitted_student(request.user,pk)
    results=student.results.select_related('subject')
    return render(request,'student.html',{'student':student,'results':results,'cgpa':calculate_cgpa(results),'manage':can_manage(request.user)})

@login_required
@require_http_methods(['GET','POST'])
def result_edit(request,pk=None):
    if not can_manage(request.user):raise PermissionDenied
    result=get_object_or_404(Result,pk=pk) if pk else None
    form=ResultForm(request.POST or None,instance=result)
    if request.method=='POST' and form.is_valid():
        obj=form.save()
        messages.success(request,'Result saved.')
        return redirect('student',pk=obj.student_id)
    return render(request,'form.html',{'form':form,'heading':'Edit marks' if result else 'Add marks'})

@login_required
@require_http_methods(['GET','POST'])
def upload_csv(request):
    if not can_manage(request.user):raise PermissionDenied
    form=CSVForm(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid():
        try:
            reader=csv.DictReader(io.StringIO(form.cleaned_data['file'].read().decode('utf-8-sig')))
            if reader.fieldnames!=['roll_number','subject_code','semester','marks']:
                raise ValueError('Invalid CSV headers. Use the sample file format.')
            rows=list(reader)
            if not rows or len(rows)>1000:raise ValueError('Provide 1 to 1,000 result rows.')
            with transaction.atomic():
                seen=set()
                for idx,row in enumerate(rows,2):
                    try:
                        student=Student.objects.get(roll_number=row['roll_number'].strip())
                        subject=Subject.objects.get(code=row['subject_code'].strip())
                        semester=int(row['semester']); marks=int(row['marks'])
                        if not 1<=semester<=8 or not 0<=marks<=100:raise ValueError('Semester or marks outside allowed range.')
                        key=(student.pk,subject.pk,semester)
                        if key in seen:raise ValueError('Duplicate student/subject/semester in CSV.')
                        seen.add(key)
                        Result.objects.update_or_create(student=student,subject=subject,semester=semester,defaults={'marks':marks})
                    except (ValueError,KeyError,TypeError,AttributeError,Student.DoesNotExist,Subject.DoesNotExist) as exc:
                        raise ValueError(f'Row {idx}: invalid student, subject, semester or marks. {exc}') from exc
            messages.success(request,f'Successfully processed {len(rows)} results.')
            return redirect('dashboard')
        except (ValueError,UnicodeError,csv.Error) as exc:
            form.add_error('file',str(exc))
    return render(request,'form.html',{'form':form,'heading':'Bulk CSV upload','csv':True})

@login_required
def pdf_report(request,pk):
    student=permitted_student(request.user,pk)
    results=list(student.results.select_related('subject'))
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4)
    style=getSampleStyleSheet()
    cgpa=calculate_cgpa(results)
    parts=[Paragraph('Academic Result Report',style['Title']),Paragraph(escape(str(student)),style['Heading2']),Paragraph(escape(student.department),style['Normal']),Spacer(1,12)]
    rows=[['Sem','Subject','Credits','Marks','Grade','Points']]
    for r in results:
        rows.append([r.semester,Paragraph(escape(r.subject.code+' - '+r.subject.name),style['Normal']),r.subject.credits,r.marks,r.grade,r.grade_point])
    table=Table(rows,colWidths=[35,215,48,45,45,48],repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#183552')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,colors.lightgrey),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)]))
    parts.extend([table,Spacer(1,14),Paragraph(f'CGPA: {cgpa if cgpa is not None else "Not available"} / 10',style['Heading2']),Paragraph('Demonstration grading scale; institutional grading policies may differ.',style['Normal'])])
    doc.build(parts)
    return HttpResponse(buf.getvalue(),content_type='application/pdf',headers={'Content-Disposition':'attachment; filename="result-report.pdf"'})
