import aiohttp
import logging
import random
from typing import Optional

logger = logging.getLogger(__name__)


class OpenAIService:
    def __init__(self):
        from config import OPENAI_API_KEY
        self.api_key = OPENAI_API_KEY

    async def make_request(self, prompt, system_message=None):
        if not self.api_key:
            return "❌ API ключ не настроен"

        # Демо-режим если API не работает или регион заблокирован
        if "403" in self.api_key or "error" in self.api_key:
            return self._get_demo_response(prompt, system_message)

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": "gpt-3.5-turbo",
                            "messages": [
                                {"role": "system", "content": system_message} if system_message else {"role": "user",
                                                                                                      "content": prompt},
                                {"role": "user", "content": prompt}
                            ],
                            "temperature": 0.7
                        }
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
                    else:
                        # Если ошибка API, переключаемся на демо-режим
                        error_text = await response.text()
                        logger.error(f"API Error: {response.status} - {error_text}")
                        return self._get_demo_response(prompt, system_message)
        except Exception as e:
            logger.error(f"Connection Error: {e}")
            return self._get_demo_response(prompt, system_message)

    def _get_demo_response(self, prompt, system_message=None):
        """Демо-ответы когда API недоступно"""

        # Для резюме
        if system_message and "резюме" in system_message.lower():
            return self._get_demo_resume(prompt)

        # Для фактов
        if "факт" in prompt.lower() or "random" in prompt.lower():
            facts = [
                "🧪 Интересный факт: Медузы существуют на Земле более 500 миллионов лет!",
                "🌌 Факт: В космосе есть облако алкоголя диаметром 463 миллиарда километров!",
                "🐝 Факт: Пчелы могут распознавать человеческие лица!",
                "🧠 Факт: Человеческий мозг генерирует около 23 ватт энергии!"
            ]
            return random.choice(facts)

        # Для квизов
        elif "квиз" in prompt.lower() or "вопрос" in prompt.lower():
            return "❓ Вопрос: Какая планета Солнечной системы имеет самые заметные кольца?\n\nПравильный ответ: Сатурн"

        # Для рекомендаций
        elif "рекомендац" in prompt.lower():
            return "🎬 Рекомендации:\n1. Начало (2010)\n2. Интерстеллар (2014)\n3. Матрица (1999)"

        # Для личностей
        elif system_message and "Эйнштейн" in system_message:
            return "💭 Как Альберт Эйнштейн: Воображение важнее знания. Знание ограничено, воображение охватывает весь мир."

        elif system_message and "Тесла" in system_message:
            return "⚡ Как Никола Тесла: Если вы хотите понять Вселенную, думайте об энергии, частоте и вибрации."

        elif system_message and "Джобс" in system_message:
            return "🍎 Как Стив Джобс: Инновация отличает лидера от догоняющего."

        # Общий ответ
        demo_responses = [
            "🤖 Это демо-режим. Для реальной работы нужен VPN или другой API провайдер.",
            "🔒 Ваш регион не поддерживается OpenAI. Используйте VPN или настройте альтернативный API.",
            "💡 Ответ в демо-режиме: Бот работает, но нужна настройка API доступа."
        ]
        return random.choice(demo_responses)

    def _get_demo_resume(self, prompt):
        """Демо-резюме на основе введенных данных"""

        if "Иван" in prompt or "ivan" in prompt.lower():
            return """📄 ПРИМЕР РЕЗЮМЕ: ИВАН ИВАНОВ

🎯 Цель: Python-разработчик / Backend Developer

👤 Контактная информация:
Иван Иванов | 📧 ivanov@email.com | 📱 +7 (999) 123-45-67
🌍 Москва | 🎂 28 лет

🎓 Образование:
МГТУ им. Баумана (2015-2020)
Факультет: Информатика и вычислительная техника
Специальность: Программная инженерия

💼 Опыт работы:
ООО "Технологии будущего" (2020 - настоящее время)
Должность: Python-разработчик
- Разработка backend на Django и FastAPI
- Оптимизация производительности приложений
- Интеграция с внешними API сервисами

🛠️ Навыки:
• Python, Django, FastAPI, Flask
• PostgreSQL, MySQL, Redis
• Docker, Git, Linux
• Английский язык: Upper-Intermediate (B2)

🏆 Достижения:
• Увеличил скорость обработки данных на 40%
• Автоматизировал процессы отчетности
• Разработал микросервисную архитектуру"""

        elif "Анна" in prompt or "anna" in prompt.lower():
            return """📄 ПРИМЕР РЕЗЮМЕ: АННА ПЕТРОВА

🎯 Цель: Frontend-разработчик / Web Designer

👤 Контактная информация:
Анна Петрова | 📧 petrova@email.com | 📱 +7 (999) 987-65-43
🌍 Санкт-Петербург | 🎂 25 лет

🎓 Образование:
СПбГУ (2016-2021)
Факультет: Прикладная математика
Специальность: Веб-разработка

💼 Опыт работы:
Студия "ВебДизайн" (2021 - настоящее время)
Должность: Frontend-разработчик
- Разработка SPA на React и Vue.js
- Создание адаптивных интерфейсов
- Оптимизация производительности веб-приложений

🛠️ Навыки:
• JavaScript, React, Vue.js, TypeScript
• HTML5, CSS3, SASS, Webpack
• Figma, Adobe Photoshop
• Английский язык: Intermediate (B1)

🏆 Достижения:
• Улучшила UX увеличив конверсию на 25%
• Разработала дизайн-систему для компании
• Оптимизировала загрузку страниц на 60%"""

        else:
            return """📄 ПРИМЕР РЕЗЮМЕ

🎯 Цель: [Укажите желаемую должность]

👤 Контактная информация:
[ФИО] | 📧 [email] | 📱 [телефон]
🌍 [Город] | 🎂 [Возраст]

🎓 Образование:
[Учебное заведение] ([Годы обучения])
[Факультет/Специальность]

💼 Опыт работы:
[Компания] ([Период работы])
[Должность]
- [Обязанности и достижения]

🛠️ Навыки:
• [Профессиональные навыки]
• [Технические навыки]
• [Языки]

🏆 Достижения:
• [Достижение 1]
• [Достижение 2]

💡 Для получения персонализированного резюме настройте API ключ OpenAI"""

    async def generate_resume(self, user_data: dict) -> str:
        """Сгенерировать резюме на основе данных пользователя"""
        from messages.text import RESUME_PROMPT

        user_info = "\n".join([f"{k}: {v}" for k, v in user_data.items() if v])
        prompt = f"Информация о кандидате:\n{user_info}"

        return await self.make_request(prompt, RESUME_PROMPT)