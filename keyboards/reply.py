from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

def main_reply_keyboard():
    """Основная реплай-клавиатура для главного меню"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎲 Интересный факт"), KeyboardButton(text="🤖 ChatGPT")],
            [KeyboardButton(text="👥 Общение с личностью"), KeyboardButton(text="🧠 Квиз")],
            [KeyboardButton(text="📝 Помощь с резюме"), KeyboardButton(text="🎥 Рекомендации")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )

def cancel_reply_keyboard():
    """Клавиатура для отмены действия"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отменить")]
        ],
        resize_keyboard=True
    )

def yes_no_keyboard():
    """Клавиатура Да/Нет"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Да"), KeyboardButton(text="❌ Нет")]
        ],
        resize_keyboard=True
    )

def resume_steps_keyboard():
    """Клавиатура для шагов резюме"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⬅️ Назад"), KeyboardButton(text="❌ Отменить")],
            [KeyboardButton(text="⏩ Пропустить шаг")]
        ],
        resize_keyboard=True
    )

def quiz_actions_keyboard():
    """Клавиатура для действий в квизе"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➡️ Следующий вопрос"), KeyboardButton(text="🔄 Новая тема")],
            [KeyboardButton(text="🏁 Завершить квиз")]
        ],
        resize_keyboard=True
    )

def recommendation_actions_keyboard():
    """Клавиатура для действий с рекомендациями"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👎 Не нравится"), KeyboardButton(text="❤️ Нравится")],
            [KeyboardButton(text="🔄 Новые рекомендации"), KeyboardButton(text="🚪 Выйти")]
        ],
        resize_keyboard=True
    )

def personality_selection_keyboard():
    """Клавиатура для выбора личности"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🧠 Эйнштейн"), KeyboardButton(text="⚡ Тесла")],
            [KeyboardButton(text="🍎 Джобс"), KeyboardButton(text="🚪 Назад")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите личность..."
    )

def quiz_topics_reply_keyboard():
    """Реплай-клавиатура для выбора темы квиза"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📜 История"), KeyboardButton(text="🔬 Наука")],
            [KeyboardButton(text="🌍 География"), KeyboardButton(text="🎬 Кино")],
            [KeyboardButton(text="🚪 Назад")]
        ],
        resize_keyboard=True
    )

def recommendation_categories_reply_keyboard():
    """Реплай-клавиатура для выбора категорий рекомендаций"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎬 Фильмы"), KeyboardButton(text="📚 Книги")],
            [KeyboardButton(text="🎵 Музыка"), KeyboardButton(text="🚪 Назад")]
        ],
        resize_keyboard=True
    )

def remove_reply_keyboard():
    """Убрать реплай-клавиатуру"""
    return ReplyKeyboardRemove()

def get_reply_keyboard_for_state(state):
    if "resume" in state:
        return resume_steps_keyboard()
    elif "quiz" in state:
        return quiz_actions_keyboard()
    elif "recommendation" in state:
        return recommendation_actions_keyboard()
    elif "personality" in state:
        return personality_selection_keyboard()
    else:
        return main_reply_keyboard()