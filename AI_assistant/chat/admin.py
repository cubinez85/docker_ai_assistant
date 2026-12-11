from django.contrib import admin
from .models import ChatSettings, KnowledgeDocument
from .embeddings import embed_texts


@admin.register(ChatSettings)
class ChatSettingsAdmin(admin.ModelAdmin):
    list_display = ("is_active", "welcome_text")


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title", "content")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Нарезка + эмбеддинги + сохранение в django_ragtime
        obj.update_chunks(embed_texts, model_name="bge-m3")
