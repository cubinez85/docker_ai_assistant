# AI Assistant (Django + DeepSeek + RAG)

Полноценный ИИ-ассистент с поддержкой Retrieval-Augmented Generation (RAG).
Стек: Django 5, DRF, PostgreSQL (pgvector), локальная модель эмбеддингов BAAI/bge-m3, DeepSeek API, Docker Compose, Nginx.

## Архитектура

Проект полностью контейнеризирован (кроме Nginx, который работает на хосте):
*   `web` — Django + Gunicorn (порт 8000 внутри контейнера, проброшен на 127.0.0.1:8095).
*   `db` — PostgreSQL 16 с расширением `pgvector`.
*   `embed` — FastAPI + BAAI/bge-m3 (порт 8096 внутри сети Docker).

## Требования к серверу

*   Ubuntu 22.04 / 24.04
*   Docker и Docker Compose (плагин `docker-compose-plugin`)
*   Nginx (установлен на хосте)
*   Минимум 4 ГБ RAM (BGE-M3 требует ~2 ГБ, PostgreSQL и Django ещё ~1 ГБ)

---

## 🚀 Развертывание с нуля (из GitHub)

### Шаг 1. Клонирование репозитория

```bash
cd /home/ваш_пользователь/
git clone https://github.com/ваш_аккаунт/AI_assistant.git
cd AI_assistant

Шаг 2. Создание необходимых папок и прав
Для работы Nginx и Docker необходимо создать папки для статики и логов, а также выдать правильные права.

# Папка для статики (Nginx будет читать её с хоста)
mkdir -p staticfiles

# Папка для логов (если будете писать туда)
mkdir -p logs

# Выдаем права (замените cubinez85 на вашего пользователя, если нужно)
# Группа www-data нужна, чтобы Nginx мог читать статику
sudo chown -R $USER:www-data staticfiles logs
sudo chmod -R 775 staticfiles logs

Шаг 3. Настройка переменных окружения
Создайте файл .env в корне проекта (рядом с docker-compose.yml) и заполните его:

# Django
SECRET_KEY=сгенерируйте_длинную_случайную_строку
DEBUG=False
ALLOWED_HOSTS=ai-assistant.cubinez.ru,localhost,127.0.0.1

# PostgreSQL
DB_PASSWORD=ваш_надежный_пароль_для_базы

# DeepSeek API
DEEPSEEK_API_KEY=sk-ваш_ключ_от_platform.deepseek.com

Шаг 4. Сборка и запуск контейнеров
docker compose up -d 

Шаг 5. Инициализация Django
Выполните эти команды строго по порядку:
# 1. Собрать статику (чтобы Nginx мог её раздавать)
docker compose exec web python manage.py collectstatic --noinput

# 2. Применить миграции (создаст таблицы и включит pgvector)
docker compose exec web python manage.py migrate

# 3. Создать суперпользователя для входа в админку
docker compose exec web python manage.py createsuperuser

Если при выполнении collectstatic возникнет ошибка Permission denied, выполните на хосте:
sudo chown -R 1000:1000 staticfiles  # где 1000 - ваш UID (проверьте командой id -u)

🔧 Обслуживание
Просмотр логов:
docker compose logs -f web
docker compose logs -f embed

Перезапуск после изменения кода:
docker compose build web && docker compose up -d web

Остановка проекта:
docker compose down
