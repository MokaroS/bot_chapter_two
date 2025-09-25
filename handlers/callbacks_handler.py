from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from messages.text import RANDOM_FACT_PROMPT, PERSONALITIES, QUIZ_TOPICS, RECOMMENDATION_CATEGORIES, RESUME_TEXTS
from keyboards.reply import (
    main_reply_keyboard,
    cancel_reply_keyboard,
    personality_selection_keyboard,
    quiz_topics_reply_keyboard,
    recommendation_categories_reply_keyboard,
    remove_reply_keyboard
)
from services.openai_service import OpenAIService
from states import GPTDialog, TalkState, QuizState, RecommendationState, ResumeState

router = Router()
openai_service = OpenAIService()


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

@router.message(F.text == "❌ Отменить")
async def cancel_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Действие отменено.",
        reply_markup=main_reply_keyboard()
    )

@router.message(F.text == "🚪 Назад")
async def back_action(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "↩️ Возвращаемся назад.",
        reply_markup=main_reply_keyboard()
    )

@router.message(F.text == "🏁 Завершить квиз")
async def finish_quiz(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "✅ Квиз завершен.",
        reply_markup=main_reply_keyboard()
    )

@router.message(F.text == "🚪 Выйти")
async def exit_recommendations(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "✅ Поиск рекомендаций завершен.",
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
                f"❓ Вопрос:\n\n{question_part}\n\n💡 Напишите ваш ответ:"
            )
        except Exception as e:
            await message.answer(
                "❌ Ошибка при генерации вопроса. Попробуйте другую тему.",
                reply_markup=quiz_topics_reply_keyboard()
            )
    else:
        cancel_action()
