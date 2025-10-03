from django.contrib import admin
from .models import TranslationJob, TranslationHistory, ModelMetadata


@admin.register(TranslationJob)
class TranslationJobAdmin(admin.ModelAdmin):
    list_display = ("id", "source_language", "status", "confidence_score", "created_at")
    list_filter = ("source_language", "status", "created_at")
    search_fields = ("id", "extracted_text", "translated_text")


@admin.register(TranslationHistory)
class TranslationHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "created_at")
    search_fields = ("original_text", "translated_text")


@admin.register(ModelMetadata)
class ModelMetadataAdmin(admin.ModelAdmin):
    list_display = ("model_name", "model_version", "accuracy", "last_updated")
    search_fields = ("model_name", "model_version")
