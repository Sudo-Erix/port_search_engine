from django import forms
from .models import PDFDocument

class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = PDFDocument
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'maritime-input', 'placeholder': 'عنوان سند را وارد کنید...'}),
            'file': forms.ClearableFileInput(attrs={'class': 'maritime-file-input', 'accept': '.pdf'})
        }
