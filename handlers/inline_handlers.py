from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from keyboards.inline import (
    start_keyboard,
    fact_again_keyboard,
    personalities_keyboard,
    quiz_topics_keyboard,
    quiz_continue_keyboard,
    recommendation_categories_keyboard,
    recommendation_actions_keyboard,
)
from keyboards.reply import (
    cancel_reply_keyboard,
    quiz_actions_keyboard
)
from messages.text import WELCOME_MESSAGE, RANDOM_FACT_PROMPT, PERSONALITIES, QUIZ_TOPICS, RECOMMENDATION_CATEGORIES, RESUME_TEXTS
from services.openai_service import OpenAIService
from states import GPTDialog, TalkState, QuizState, RecommendationState, ResumeState

router = Router()
openai_service = OpenAIService()




@router.callback_query(F.data == "start")
async def start_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        WELCOME_MESSAGE,  # Используем константу вместо хардкода
        reply_markup=start_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "random_fact")
async def random_fact_handler(callback: CallbackQuery):
    await callback.message.answer("🔍 Ищу интересный факт...")

    try:
        response = await openai_service.make_request(RANDOM_FACT_PROMPT)
        await callback.message.answer(
            f"🎲 Интересный факт:\n\n{response}",
            reply_markup=fact_again_keyboard()
        )
    except Exception as e:
        await callback.message.answer(
            "❌ Произошла ошибка при получении факта. Попробуйте позже.",
            reply_markup=start_keyboard()
        )
    await callback.answer()


@router.callback_query(F.data == "chat_gpt")
async def chat_gpt_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "🤖 Режим ChatGPT активирован. Отправьте ваш вопрос:",
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(GPTDialog.message)
    await callback.answer()


@router.callback_query(F.data == "talk_person")
async def talk_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "👥 Выберите личность для общения:",
        reply_markup=personalities_keyboard()
    )
    await state.set_state(TalkState.choosing_personality)
    await callback.answer()


@router.callback_query(F.data.startswith("person_"))
async def choose_personality(callback: CallbackQuery, state: FSMContext):
    personality_map = {
        "person_einstein": "einstein",
        "person_tesla": "tesla",
        "person_jobs": "jobs"
    }

    personality_key = personality_map.get(callback.data)
    if personality_key and personality_key in PERSONALITIES:
        personality = PERSONALITIES[personality_key]

        await state.update_data(
            personality=personality_key,
            system_prompt=personality["prompt"]
        )

        await callback.message.answer(
            f"🎭 Теперь вы общаетесь с {personality['name']}!\n\n"
            f"Отправьте сообщение для начала диалога:",
            reply_markup=cancel_reply_keyboard()
        )
        await state.set_state(TalkState.talking)
    await callback.answer()


@router.callback_query(F.data == "quiz")
async def quiz_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "🧠 Выберите тему для квиза:",
        reply_markup=quiz_topics_keyboard()
    )
    await state.set_state(QuizState.choosing_topic)
    await state.update_data(score=0, total=0)
    await callback.answer()


@router.callback_query(F.data.startswith("quiz_"))
async def choose_quiz_topic(callback: CallbackQuery, state: FSMContext):
    topic_map = {
        "quiz_history": "history",
        "quiz_science": "science",
        "quiz_geography": "geography",
        "quiz_movies": "movies"
    }

    topic = topic_map.get(callback.data)
    if topic and topic in QUIZ_TOPICS:
        topic_name = QUIZ_TOPICS[topic]

        await state.update_data(current_topic=topic)
        await callback.message.answer(f"📚 Тема: {topic_name}\n\nГенерирую вопрос...")

        prompt = f"Придумай интересный вопрос викторины на тему {topic_name}. " \
                 f"Вопрос должен быть на русском языке и иметь четкий правильный ответ. " \
                 f"В конце ответа напиши 'Правильный ответ: [ответ]'"

        try:
            response = await openai_service.make_request(prompt)
            await state.update_data(current_question=response)
            await state.set_state(QuizState.waiting_answer)

            question_part = response.split('Правильный ответ:')[0].strip()
            await callback.message.answer(
                f"❓ Вопрос:\n\n{question_part}\n\n💡 Напишите ваш ответ:",
                reply_markup=quiz_actions_keyboard()
            )
        except Exception as e:
            await callback.message.answer(
                "❌ Ошибка при генерации вопроса. Попробуйте другую тему.",
                reply_markup=quiz_topics_keyboard()
            )
    await callback.answer()


@router.callback_query(F.data == "quiz_next")
async def next_quiz_question(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    topic = data.get('current_topic')

    if topic and topic in QUIZ_TOPICS:
        topic_name = QUIZ_TOPICS[topic]

        await callback.message.answer("🔍 Генерирую следующий вопрос...")

        prompt = f"Придумай следующий интересный вопрос викторины на тему {topic_name}. " \
                 f"Вопрос должен быть на русском языке и иметь четкий правильный ответ. " \
                 f"В конце ответа напиши 'Правильный ответ: [ответ]'"

        try:
            response = await openai_service.make_request(prompt)
            await state.update_data(current_question=response)

            question_part = response.split('Правильный answer:')[0].strip()
            await callback.message.answer(
                f"❓ Вопрос:\n\n{question_part}\n\n💡 Напишите ваш ответ:",
                reply_markup=quiz_continue_keyboard()
            )
        except Exception as e:
            await callback.message.answer(
                "❌ Ошибка при генерации вопроса. Попробуйте позже.",
                reply_markup=quiz_continue_keyboard()
            )
    await callback.answer()


@router.callback_query(F.data == "recommendations")
async def recommendations_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "🎯 Выберите категорию рекомендаций:",
        reply_markup=recommendation_categories_keyboard()
    )
    await state.set_state(RecommendationState.choosing_category)
    await callback.answer()


@router.callback_query(F.data.startswith("rec_"))
async def choose_recommendation_category(callback: CallbackQuery, state: FSMContext):
    category_map = {
        "rec_movies": "movies",
        "rec_books": "books",
        "rec_music": "music"
    }

    category = category_map.get(callback.data)
    if category and category in RECOMMENDATION_CATEGORIES:
        category_name = RECOMMENDATION_CATEGORIES[category]

        await state.update_data(current_category=category, disliked_items=[])
        await callback.message.answer(
            f"🎬 Выбрана категория: {category_name}\n\n"
            f"📝 Напишите предпочитаемый жанр (например: фантастика, детектив, рок):",
            reply_markup=cancel_reply_keyboard()
        )
        await state.set_state(RecommendationState.choosing_genre)
    await callback.answer()


@router.callback_query(F.data == "rec_dislike")
async def dislike_recommendation(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    category = data.get('current_category', 'movies')
    genre = data.get('current_genre', '')

    await callback.message.answer(f"🔍 Ищу новые рекомендации в жанре {genre}...")

    prompt = f"Предложи 3 новых рекомендации в жанре {genre}. " \
             f"Для каждого укажи название и краткое описание. Ответ на русском."

    response = await openai_service.make_request(prompt)
    await state.update_data(current_recommendations=response)

    await callback.message.answer(
        f"🎯 Новые рекомендации:\n\n{response}",
        reply_markup=recommendation_actions_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "resume_help")
async def resume_help_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        RESUME_TEXTS["ask_name"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_name)
    await state.update_data(resume_data={})
    await callback.answer()


@router.callback_query(F.data == "resume_start")
async def resume_start_handler(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        RESUME_TEXTS["ask_name"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_name)
    await state.update_data(resume_data={})
    await callback.answer()