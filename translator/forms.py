from django import forms
from django.core.exceptions import ValidationError
from .models import TranslationJob, TranslationHistory


ALLOWED_TYPES = (
    'image/jpeg', 'image/png', 'image/webp', 'application/pdf'
)
MAX_SIZE = 10 * 1024 * 1024  # 10MB


class UploadForm(forms.ModelForm):
    class Meta:
        model = TranslationJob
        fields = ['source_language', 'file_upload']

    def clean_file_upload(self):
        f = self.cleaned_data['file_upload']
        if f.content_type not in ALLOWED_TYPES:
            raise ValidationError('Unsupported file type')
        if f.size > MAX_SIZE:
            raise ValidationError('File too large (max 10MB)')
        return f


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = TranslationHistory
        fields = ['feedback']
