from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command  # ДОБАВЛЕНО: импорт Command
from aiogram.fsm.context import FSMContext
from messages.text import WELCOME_MESSAGE  # ДОБАВЛЕНО: импорт WELCOME_MESSAGE
from messages.text import RANDOM_FACT_PROMPT, PERSONALITIES, QUIZ_TOPICS, RECOMMENDATION_CATEGORIES, RESUME_TEXTS
from keyboards.inline import start_keyboard
from keyboards.reply import (
    main_reply_keyboard,
    cancel_reply_keyboard,
    personality_selection_keyboard,
    quiz_topics_reply_keyboard,
    recommendation_categories_reply_keyboard,
    quiz_actions_keyboard
)
from services.openai_service import OpenAIService
from states import GPTDialog, TalkState, QuizState, RecommendationState, ResumeState

router = Router()
openai_service = OpenAIService()


# ДОБАВЛЕНО: Обработчик команды /start
@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        WELCOME_MESSAGE,
        reply_markup=start_keyboard()  # Используем inline-клавиатуру
    )


@router.message(F.text == "❌ Отменить")
async def cancel_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Действие отменено.",
        reply_markup=main_reply_keyboard()
    )


# Обработчики для реплай-кнопок
@router.message(F.text == "🎲 Интересный факт")
async def random_fact_handler(message: Message):
    await message.answer("🔍 Ищу интересный факт...")

    try:
        response = await openai_service.make_request(RANDOM_FACT_PROMPT)
        await message.answer(
            f"🎲 Интересный факт:\n\n{response}",
            reply_markup=main_reply_keyboard()
        )
    except Exception as e:
        await message.answer(
            "❌ Произошла ошибка при получении факта. Попробуйте позже.",
            reply_markup=main_reply_keyboard()
        )


@router.message(F.text == "🤖 ChatGPT")
async def chat_gpt_start(message: Message, state: FSMContext):
    await message.answer(
        "🤖 Режим ChatGPT активирован. Отправьте ваш вопрос:",
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(GPTDialog.message)


@router.message(F.text == "👥 Общение с личностью")
async def talk_start(message: Message, state: FSMContext):
    await message.answer(
        "👥 Выберите личность для общения:",
        reply_markup=personality_selection_keyboard()
    )
    await state.set_state(TalkState.choosing_personality)


@router.message(F.text == "🧠 Квиз")
async def quiz_start(message: Message, state: FSMContext):
    await message.answer(
        "🧠 Выберите тему для квиза:",
        reply_markup=quiz_topics_reply_keyboard()
    )
    await state.set_state(QuizState.choosing_topic)
    await state.update_data(score=0, total=0)


@router.message(F.text == "🎥 Рекомендации")
async def recommendations_start(message: Message, state: FSMContext):
    await message.answer(
        "🎯 Выберите категорию рекомендаций:",
        reply_markup=recommendation_categories_reply_keyboard()
    )
    await state.set_state(RecommendationState.choosing_category)


@router.message(F.text == "📝 Помощь с резюме")
async def resume_start_handler(message: Message, state: FSMContext):
    await message.answer(
        RESUME_TEXTS["ask_name"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_name)
    await state.update_data(resume_data={})


# Обработчики выбора из реплай-клавиатур
@router.message(TalkState.choosing_personality)
async def choose_personality(message: Message, state: FSMContext):
    personality_map = {
        "🧠 Эйнштейн": "einstein",
        "⚡ Тесла": "tesla",
        "🍎 Джобс": "jobs"
    }

    personality_key = personality_map.get(message.text)
    if personality_key and personality_key in PERSONALITIES:
        personality = PERSONALITIES[personality_key]

        await state.update_data(
            personality=personality_key,
            system_prompt=personality["prompt"]
        )

        await message.answer(
            f"🎭 Теперь вы общаетесь с {personality['name']}!\n\n"
            f"Отправьте сообщение для начала диалога:",
            reply_markup=cancel_reply_keyboard()
        )
        await state.set_state(TalkState.talking)
    else:
        await message.answer("Пожалуйста, выберите личность из клавиатуры:")


@router.message(RecommendationState.choosing_category)
async def choose_recommendation_category(message: Message, state: FSMContext):
    category_map = {
        "🎬 Фильмы": "movies",
        "📚 Книги": "books",
        "🎵 Музыка": "music"
    }

    category = category_map.get(message.text)
    if category and category in RECOMMENDATION_CATEGORIES:
        category_name = RECOMMENDATION_CATEGORIES[category]

        await state.update_data(current_category=category, disliked_items=[])
        await message.answer(
            f"🎬 Выбрана категория: {category_name}\n\n"
            f"📝 Напишите предпочитаемый жанр (например: фантастика, детектив, рок):",
            reply_markup=cancel_reply_keyboard()
        )
        await state.set_state(RecommendationState.choosing_genre)
    else:
        await message.answer("Пожалуйста, выберите категорию из клавиатуры:")


@router.message(F.text == "🚪 Назад")
async def back_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "↩️ Возвращаемся назад.",
        reply_markup=main_reply_keyboard()
    )


@router.message(QuizState.choosing_topic)
async def choose_quiz_topic(message: Message, state: FSMContext):
    topic_map = {
        "📜 История": "history",
        "🔬 Наука": "science",
        "🌍 География": "geography",
        "🎬 Кино": "movies"
    }

    topic = topic_map.get(message.text)
    if topic and topic in QUIZ_TOPICS:
        topic_name = QUIZ_TOPICS[topic]

        await state.update_data(current_topic=topic)
        await message.answer(f"📚 Тема: {topic_name}\n\nГенерирую вопрос...")

        prompt = f"Придумай интересный вопрос викторины на тему {topic_name}. " \
                 f"Вопрос должен быть на русском языке и иметь четкий правильный ответ. " \
                 f"В конце ответа напиши 'Правильный ответ: [ответ]'"

        try:
            response = await openai_service.make_request(prompt)
            await state.update_data(current_question=response)
            await state.set_state(QuizState.waiting_answer)

            question_part = response.split('Правильный ответ:')[0].strip()
            await message.answer(
                f"❓ Вопрос:\n\n{question_part}\n\n💡 Напишите ваш ответ:",
                reply_markup=quiz_actions_keyboard()
            )
        except Exception as e:
            await message.answer(
                "❌ Ошибка при генерации вопроса. Попробуйте другую тему.",
                reply_markup=quiz_topics_reply_keyboard()
            )
    else:
        await cancel_action(message, state)


@router.message(QuizState.waiting_answer, F.text == "➡️ Следующий вопрос")
async def next_question_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    topic = data.get('current_topic')

    if topic and topic in QUIZ_TOPICS:
        topic_name = QUIZ_TOPICS[topic]

        await message.answer("🔍 Генерирую следующий вопрос...")

        prompt = f"Придумай следующий интересный вопрос викторины на тему {topic_name}. " \
                 f"Вопрос должен быть на русском языке и иметь четкий правильный ответ. " \
                 f"В конце ответа напиши 'Правильный ответ: [ответ]'"

        try:
            response = await openai_service.make_request(prompt)
            await state.update_data(current_question=response)

            question_part = response.split('Правильный ответ:')[0].strip()
            await message.answer(
                f"❓ Вопрос:\n\n{question_part}\n\n💡 Напишите ваш ответ:",
                reply_markup=quiz_actions_keyboard()
            )
        except Exception as e:
            await message.answer(
                "❌ Ошибка при генерации вопроса. Попробуйте позже.",
                reply_markup=quiz_actions_keyboard()
            )


@router.message(QuizState.waiting_answer, F.text == "🔄 Новая тема")
async def new_topic_handler(message: Message, state: FSMContext):
    await state.set_state(QuizState.choosing_topic)
    await message.answer(
        "🧠 Выберите новую тему для квиза:",
        reply_markup=quiz_topics_reply_keyboard()
    )


@router.message(QuizState.waiting_answer, F.text == "🏁 Завершить квиз")
async def finish_quiz_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    score = data.get('score', 0)
    total = data.get('total', 0)

    await message.answer(
        f"🏁 Квиз завершен!\n\n📊 Ваш результат: {score}/{total}",
        reply_markup=main_reply_keyboard()
    )
    await state.clear()


@router.message(QuizState.waiting_answer)
async def check_quiz_answer(message: Message, state: FSMContext):
    if message.text in ["➡️ Следующий вопрос", "🔄 Новая тема", "🏁 Завершить квиз"]:
        return

    data = await state.get_data()
    current_question = data.get('current_question', '')
    score = data.get('score', 0)
    total = data.get('total', 0)

    if 'Правильный ответ:' in current_question:
        correct_answer = current_question.split('Правильный ответ:')[1].strip()
        user_answer = message.text.strip()

        if user_answer.lower() in correct_answer.lower() or correct_answer.lower() in user_answer.lower():
            score += 1
            await message.answer("✅ Правильно! 🎉")
        else:
            await message.answer(f"❌ Неправильно. Правильный ответ: {correct_answer}")

        total += 1
        await state.update_data(score=score, total=total)

        await message.answer(
            f"📊 Текущий счет: {score}/{total}\n\n"
            f"Выберите действие:",
            reply_markup=quiz_actions_keyboard()
        )


@router.message(F.text == "🚪 Выйти")
async def exit_recommendations(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "✅ Поиск рекомендаций завершен.",
        reply_markup=main_reply_keyboard()
    )