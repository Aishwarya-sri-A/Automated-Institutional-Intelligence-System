from django import forms
from aiis_core.models import Institution

class InstitutionForm(forms.ModelForm):
    class Meta:
        model = Institution
        fields = ['college_name', 'college_url']
        widgets = {
            'college_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter College Name'}),
            'college_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.edu'}),
        }

class CSVUploadForm(forms.Form):
    csv_file = forms.FileField(
        label='Upload CSV File',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.csv'})
    )
