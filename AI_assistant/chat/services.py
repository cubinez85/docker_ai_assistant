import requests
from django.conf import settings

def ask_deepseek(user_message, system_prompt):
    headers = {
        "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "max_tokens": 1024
    }
    resp = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        json=payload,
        headers=headers,
        timeout=30
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]
