from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from services.openai_service import OpenAIService
from keyboards.reply import main_reply_keyboard, cancel_reply_keyboard, remove_reply_keyboard
from states import GPTDialog, TalkState, QuizState, RecommendationState, ResumeState

router = Router()
openai_service = OpenAIService()


@router.message(GPTDialog.message)
async def handle_gpt_question(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Режим ChatGPT отменен.", reply_markup=main_reply_keyboard())
        return

    await message.answer("🤔 Думаю над ответом...")

    response = await openai_service.make_request(message.text)

    await message.answer(
        f"💡 Ответ:\n\n{response}",
        reply_markup=cancel_reply_keyboard()
    )


@router.message(TalkState.talking)
async def handle_talk_message(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Диалог завершен.", reply_markup=main_reply_keyboard())
        return

    data = await state.get_data()
    system_prompt = data.get("system_prompt", "")

    await message.answer("💭 Ваш собеседник думает...")

    response = await openai_service.make_request(
        prompt=message.text,
        system_message=system_prompt
    )

    await message.answer(
        f"💬 Ответ:\n\n{response}",
        reply_markup=cancel_reply_keyboard()
    )


@router.message(QuizState.waiting_answer)
async def check_quiz_answer(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Квиз отменен.", reply_markup=main_reply_keyboard())
        return

    data = await state.get_data()
    question_text = data.get("current_question", "")
    score = data.get("score", 0)
    total = data.get("total", 0)

    if "Правильный ответ:" in question_text:
        correct_answer = question_text.split("Правильный ответ:")[1].strip().lower()
        user_answer = message.text.strip().lower()

        total += 1
        is_correct = correct_answer in user_answer or user_answer in correct_answer

        if is_correct:
            score += 1
            result_text = "✅ Правильно!"
        else:
            result_text = f"❌ Неправильно. Правильный ответ: {correct_answer}"

        await state.update_data(score=score, total=total)

        from keyboards.reply import quiz_actions_keyboard
        await message.answer(
            f"{result_text}\n\n📊 Счет: {score}/{total}",
            reply_markup=quiz_actions_keyboard()
        )
    await state.set_state(QuizState.choosing_topic)


@router.message(RecommendationState.choosing_genre)
async def get_recommendation_genre(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Поиск рекомендаций отменен.", reply_markup=main_reply_keyboard())
        return

    genre = message.text.strip()
    data = await state.get_data()
    category = data.get("current_category", "movies")
    disliked_items = data.get("disliked_items", [])

    category_names = {
        "movies": "фильмов",
        "books": "книг",
        "music": "музыки"
    }

    category_name = category_names.get(category, "рекомендаций")

    await message.answer(f"🔍 Ищу рекомендации {category_name} в жанре {genre}...")

    dislike_text = ""
    if disliked_items:
        dislike_text = f" Не предлагай: {', '.join(disliked_items)}."

    prompt = f"Предложи 3 рекомендации {category_name} в жанре {genre}.{dislike_text} " \
             f"Для каждого укажи название и краткое описание. Ответ на русском."

    response = await openai_service.make_request(prompt)

    await state.update_data(current_recommendations=response, current_genre=genre)
    await state.set_state(RecommendationState.showing_recommendations)

    from keyboards.reply import recommendation_actions_keyboard
    await message.answer(
        f"🎯 Рекомендации:\n\n{response}",
        reply_markup=recommendation_actions_keyboard()
    )


@router.message(RecommendationState.showing_recommendations)
async def handle_recommendation_actions(message: Message, state: FSMContext):
    if message.text == "🚪 Выйти":
        await state.clear()
        await message.answer("✅ Поиск рекомендаций завершен.", reply_markup=main_reply_keyboard())
        return
    elif message.text == "🔄 Новые рекомендации":
        data = await state.get_data()
        category = data.get("current_category", "movies")
        genre = data.get("current_genre", "")

        await message.answer(f"🔍 Ищу новые рекомендации в жанре {genre}...")

        prompt = f"Предложи 3 новых рекомендации в жанре {genre}. " \
                 f"Для каждого укажи название и краткое описание. Ответ на русском."

        response = await openai_service.make_request(prompt)
        await state.update_data(current_recommendations=response)

        from keyboards.reply import recommendation_actions_keyboard
        await message.answer(
            f"🎯 Новые рекомендации:\n\n{response}",
            reply_markup=recommendation_actions_keyboard()
        )
    else:
        await message.answer("Используйте кнопки для управления рекомендациями:")


@router.message(ResumeState.waiting_name)
async def process_resume_name(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Создание резюме отменено.", reply_markup=main_reply_keyboard())
        return

    await state.update_data(name=message.text)
    from messages.text import RESUME_TEXTS
    await message.answer(
        RESUME_TEXTS["ask_education"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_education)


@router.message(ResumeState.waiting_education)
async def process_resume_education(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Создание резюме отменено.", reply_markup=main_reply_keyboard())
        return

    await state.update_data(education=message.text)
    from messages.text import RESUME_TEXTS
    await message.answer(
        RESUME_TEXTS["ask_experience"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_experience)


@router.message(ResumeState.waiting_experience)
async def process_resume_experience(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Создание резюме отменено.", reply_markup=main_reply_keyboard())
        return

    await state.update_data(experience=message.text)
    from messages.text import RESUME_TEXTS
    await message.answer(
        RESUME_TEXTS["ask_skills"],
        reply_markup=cancel_reply_keyboard()
    )
    await state.set_state(ResumeState.waiting_skills)


@router.message(ResumeState.waiting_skills)
async def process_resume_skills(message: Message, state: FSMContext):
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("❌ Создание резюме отменено.", reply_markup=main_reply_keyboard())
        return

    await state.update_data(skills=message.text)
    await message.answer("⚡ Генерирую ваше резюме...")

    data = await state.get_data()

    resume_info = f"""
Имя: {data.get('name', 'Не указано')}
Образование: {data.get('education', 'Не указано')}
Опыт работы: {data.get('experience', 'Не указано')}
Навыки: {data.get('skills', 'Не указано')}
"""

    try:
        response = await openai_service.make_request(
            prompt=resume_info,
            system_message="Ты HR-специалист. Создай профессиональное резюме на основе предоставленной информации."
        )

        await message.answer(
            f"📄 Ваше резюме:\n\n{response}",
            reply_markup=main_reply_keyboard()
        )

    except Exception as e:
        await message.answer(
            "❌ Ошибка при создании резюме. Попробуйте позже.",
            reply_markup=main_reply_keyboard()
        )

    await state.clear()


@router.message()
async def handle_unknown_message(message: Message):
    await message.answer(
        "🤖 Я не понял ваше сообщение. Используйте кнопки меню.",
        reply_markup=main_reply_keyboard()
    )