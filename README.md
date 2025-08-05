# GenAI Files Manager Agent

## Опис

Цей проект — агент на базі LLM, який дозволяє керувати файлами у спільній папці (`/app/data`) через інтерфейс Streamlit або через запити до FastAPI. Агент може створювати та видаляти файли, а також відповідати на питання.

## Швидкий старт

### 1. Клонування репозиторію

```bash
git clone https://github.com/sharmazan/ai-agent-test
cd ai-agent-test
git checkout files-manager
```

### 2. Налаштування змінних оточення

Створіть файл `.env` у корені проекту та додайте ваш OpenAI API ключ:

```
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Запуск через Docker Compose

```bash
docker-compose up --build
```

- FastAPI бекенд буде доступний на порту **8000**
- Streamlit UI — на порту **8503**

### 4. Використання

#### Через веб-інтерфейс

1. Перейдіть у браузері на [http://localhost:8503](http://localhost:8503)
2. На вкладці **Files in the folder** ви побачите список файлів у папці `data` та кнопку для оновлення.
3. На вкладці **Ask Agent** можна ставити питання агенту, наприклад:
   - `Create a file test1.txt`
   - `Delete file test1.txt`

#### Через API

- **Отримати список файлів:**
  ```
  POST http://localhost:8000/get_files
  ```
- **Задати питання агенту:**
  ```
  POST http://localhost:8000/query
  {
    "question": "Create a file test2.txt"
  }
  ```

## Структура проекту

- `app/` — бекенд FastAPI та логіка агента
- `ui/` — Streamlit інтерфейс
- `data/` — спільна папка для файлів (монтується у Docker)
- `docker-compose.yaml` — запуск усіх сервісів

## Примітки

- Всі операції з файлами виконуються лише у папці `/app/data`.
- Для роботи потрібен OpenAI API ключ.
- Агент працює з простими текстовими командами англійською або українською.

---
