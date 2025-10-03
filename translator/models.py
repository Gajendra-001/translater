from django.db import models


class TranslationJob(models.Model):
    LANGUAGE_CHOICES = [
        ('nep', 'Nepali'),
        ('sin', 'Sinhalese'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    source_language = models.CharField(max_length=3, choices=LANGUAGE_CHOICES)
    file_upload = models.FileField(upload_to='uploads/')
    extracted_text = models.TextField(blank=True)
    translated_text = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    confidence_score = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Job {self.id} ({self.get_source_language_display()}) - {self.status}"


class TranslationHistory(models.Model):
    job = models.ForeignKey(TranslationJob, on_delete=models.CASCADE, related_name='histories')
    original_text = models.TextField()
    translated_text = models.TextField()
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"History for Job {self.job_id}"


class ModelMetadata(models.Model):
    model_name = models.CharField(max_length=128)
    model_version = models.CharField(max_length=64)
    last_updated = models.DateTimeField(auto_now=True)
    accuracy = models.FloatField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.model_name} v{self.model_version}"
