from django import forms
from .models import Result
class ResultForm(forms.ModelForm):
    class Meta:
        model=Result
        fields=('student','subject','semester','marks')
class CSVForm(forms.Form):
    file=forms.FileField(help_text='CSV headers: roll_number,subject_code,semester,marks. Maximum 1 MB and 1,000 rows.')
    def clean_file(self):
        f=self.cleaned_data['file']
        if f.size>1024*1024:
            raise forms.ValidationError('File size must be 1 MB or less.')
        return f
