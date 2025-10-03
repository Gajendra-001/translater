from rest_framework import serializers
from .models import TranslationJob, TranslationHistory


class TranslationJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = TranslationJob
        fields = (
            'id', 'source_language', 'file_upload', 'extracted_text',
            'translated_text', 'status', 'confidence_score',
            'created_at', 'updated_at'
        )
        read_only_fields = ('extracted_text', 'translated_text', 'status', 'confidence_score', 'created_at', 'updated_at')


class TranslationHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TranslationHistory
        fields = ('id', 'job', 'original_text', 'translated_text', 'feedback', 'created_at')
        read_only_fields = ('created_at',)
