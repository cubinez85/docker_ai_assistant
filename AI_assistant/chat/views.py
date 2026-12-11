from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import ChatSettings, KnowledgeDocument
from .services import ask_deepseek
from .embeddings import embed_texts

from django_ragtime.models import EmbeddingChunk


def home(request):
    settings_obj = ChatSettings.objects.first()
    welcome = (
        settings_obj.welcome_text
        if settings_obj
        else "Здравствуйте! Я ваш ИИ помощник, чем могу помочь?"
    )
    return render(request, 'chat/home.html', {'welcome': welcome})


def _rag_context(user_msg: str, limit: int = 3) -> str:
    """Возвращает склеенный текст релевантных фрагментов или пустую строку.

    Никогда не бросает исключение наружу — если RAG недоступен,
    чат продолжает работать без контекста.
    """
    try:
        query_vec = embed_texts([user_msg])[0]
    except Exception as e:
        print(f"[RAG] embed_texts failed: {e}")
        return ""

    try:
        chunks = (
            EmbeddingChunk.objects
            .for_model(KnowledgeDocument)
            .nearest_parents(query_vec, limit=limit)
        )
    except Exception as e:
        print(f"[RAG] nearest_parents failed: {e}")
        return ""

    try:
        chunks_list = list(chunks)
    except TypeError:
        return ""

    texts = [getattr(c, "text", "") for c in chunks_list if getattr(c, "text", "")]
    print(f"[RAG] found {len(texts)} chunks")
    return "\n\n".join(texts)


@api_view(['POST'])
def chat_api(request):
    user_msg = request.data.get('message', '')
    if not user_msg:
        return Response({'error': 'Пустое сообщение'}, status=400)

    settings_obj = ChatSettings.objects.first()
    base_prompt = (
        settings_obj.system_prompt
        if settings_obj
        else "Ты полезный ИИ помощник."
    )

    context = _rag_context(user_msg, limit=3)

    if context:
        system_prompt = (
            base_prompt
            + "\n\nИспользуй следующую информацию из базы знаний, "
              "если она относится к вопросу. Если информации нет — "
              "отвечай из общих знаний:\n\n"
            + context
        )
    else:
        system_prompt = base_prompt

    try:
        answer = ask_deepseek(user_msg, system_prompt)
    except Exception as e:
        answer = f"Ошибка при обращении к DeepSeek: {str(e)}"

    return Response({'reply': answer})
