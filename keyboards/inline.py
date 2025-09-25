from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def start_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='🎲 Интересный факт', callback_data='random_fact')],
        [InlineKeyboardButton(text='🤖 ChatGPT', callback_data='chat_gpt')],
        [InlineKeyboardButton(text='👥 Общение с личностью', callback_data='talk_person')],
        [InlineKeyboardButton(text='🧠 Квиз', callback_data='quiz')],
        [InlineKeyboardButton(text='📝 Помощь с резюме', callback_data='resume_help')],
        [InlineKeyboardButton(text='🎥 Рекомендации', callback_data='recommendations')],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def end_session_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='🚪 Закончить', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def fact_again_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='🎯 Хочу еще факт', callback_data='random_fact')],
        [InlineKeyboardButton(text='🚪 Закончить', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def personalities_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='🧠 Альберт Эйнштейн', callback_data='person_einstein')],
        [InlineKeyboardButton(text='⚡ Никола Тесла', callback_data='person_tesla')],
        [InlineKeyboardButton(text='🍎 Стив Джобс', callback_data='person_jobs')],
        [InlineKeyboardButton(text='🚪 Назад', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def quiz_topics_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='📜 История', callback_data='quiz_history')],
        [InlineKeyboardButton(text='🔬 Наука', callback_data='quiz_science')],
        [InlineKeyboardButton(text='🌍 География', callback_data='quiz_geography')],
        [InlineKeyboardButton(text='🎬 Кино', callback_data='quiz_movies')],
        [InlineKeyboardButton(text='🚪 Назад', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def quiz_continue_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='➡️ Следующий вопрос', callback_data='quiz_next')],
        [InlineKeyboardButton(text='🔄 Сменить тему', callback_data='quiz')],
        [InlineKeyboardButton(text='🚪 Закончить', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def recommendation_categories_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='🎬 Фильмы', callback_data='rec_movies')],
        [InlineKeyboardButton(text='📚 Книги', callback_data='rec_books')],
        [InlineKeyboardButton(text='🎵 Музыка', callback_data='rec_music')],
        [InlineKeyboardButton(text='🚪 Назад', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def recommendation_actions_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='👎 Не нравится', callback_data='rec_dislike')],
        [InlineKeyboardButton(text='❤️ Нравится', callback_data='rec_like')],  # ДОБАВЛЕНО
        [InlineKeyboardButton(text='🚪 Закончить', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def resume_help_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='📝 Начать заполнение', callback_data='resume_start')],
        [InlineKeyboardButton(text='🚪 Назад', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def resume_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='📝 Начать создание', callback_data='resume_start')],
        [InlineKeyboardButton(text='🚪 Назад', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)

def resume_cancel_keyboard():
    kb_list = [
        [InlineKeyboardButton(text='❌ Отменить', callback_data='start')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb_list)