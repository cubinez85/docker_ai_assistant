from django.db import models
from django_ragtime.models import EmbeddingMixin

class ChatSettings(models.Model):
    is_active = models.BooleanField(default=True, verbose_name="Чат включён")
    welcome_text = models.TextField(
        default="Здравствуйте! Я ваш ИИ помощник, чем могу помочь?",
        verbose_name="Приветствие"
    )
    system_prompt = models.TextField(
        default="Ты полезный ИИ помощник. Отвечай кратко и по делу.",
        verbose_name="Системный промпт для DeepSeek"
    )

    class Meta:
        verbose_name = "Настройка чата"
        verbose_name_plural = "Настройки чата"

    def __str__(self):
        return "Настройки AI Assistant"

class KnowledgeDocument(EmbeddingMixin, models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Содержимое")
    
    class Meta:
        verbose_name = "Документ базы знаний"
        verbose_name_plural = "База знаний"
