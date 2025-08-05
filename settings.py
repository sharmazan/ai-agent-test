import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Завантажуємо змінні середовища з .env файлу
load_dotenv()

class Settings(BaseSettings):
    # Ключ API для OpenAI (обов’язково треба вказати у .env)
    openai_api_key: str
    
    # Шлях для збереження PDF
    pdf_storage_path: str = "data"
    # Ініціалізуємо шлях для збереження PDF, якщо не існує
    if not os.path.exists(pdf_storage_path):
        os.makedirs(pdf_storage_path)
    
    # Ім’я колекції в ChromaDB для збереження embedding-ів
    chroma_collection_name: str = "pdf_docs"
    chroma_persist_dir: str = "chroma_db"
    
    # Налаштування хоста і порту для FastAPI
    fastapi_host: str = "0.0.0.0"
    fastapi_port: int = 8000
    
    # Порт для Streamlit UI
    streamlit_port: int = 8503

    class Config:
        # Файл, де зберігаються змінні середовища
        env_file = ".env"
        env_file_encoding = "utf-8"

# Створюємо єдиний об’єкт налаштувань, який імпортуємо по всьому проєкту
settings = Settings() # type: ignore