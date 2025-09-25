import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TOKEN')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

if not TOKEN:
    print("❌ Токен Telegram бота не найден!")
    exit(1)

if not OPENAI_API_KEY:
    print("❌ Ключ OpenAI не найден!")
    exit(1)