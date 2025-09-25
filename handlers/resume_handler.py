from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states import ResumeState
from messages.text import RESUME_TEXTS, RESUME_PROMPT
from keyboards.inline import resume_keyboard, resume_cancel_keyboard, end_session_keyboard
from services.openai_service import OpenAIService

router = Router()
openai_service = OpenAIService()


@router.callback_query(F.data == "resume_help")
async def resume_help_handler(callback: CallbackQuery):
    await callback.message.answer(
        RESUME_TEXTS["start"],
        reply_markup=resume_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "resume_start")
async def resume_start_handler(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        RESUME_TEXTS["ask_name"],
        reply_markup=resume_cancel_keyboard()
    )
    await state.set_state(ResumeState.waiting_name)
    await state.update_data({})
    await callback.answer()


@router.message(ResumeState.waiting_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer(
        RESUME_TEXTS["ask_education"],
        reply_markup=resume_cancel_keyboard()
    )
    await state.set_state(ResumeState.waiting_education)


@router.message(ResumeState.waiting_education)
async def process_education(message: Message, state: FSMContext):
    await state.update_data(education=message.text)
    await message.answer(
        RESUME_TEXTS["ask_experience"],
        reply_markup=resume_cancel_keyboard()
    )
    await state.set_state(ResumeState.waiting_experience)


@router.message(ResumeState.waiting_experience)
async def process_experience(message: Message, state: FSMContext):
    await state.update_data(experience=message.text)
    await message.answer(
        RESUME_TEXTS["ask_skills"],
        reply_markup=resume_cancel_keyboard()
    )
    await state.set_state(ResumeState.waiting_skills)


@router.message(ResumeState.waiting_skills)
async def process_skills(message: Message, state: FSMContext):
    await state.update_data(skills=message.text)
    data = await state.get_data()

    await message.answer("⚡ Генерирую ваше резюме...")

    resume_text = f"""
Имя: {data.get('name', '')}
Образование: {data.get('education', '')}
Опыт: {data.get('experience', '')}
Навыки: {data.get('skills', '')}
"""

    result = await openai_service.make_request(
        resume_text,
        RESUME_PROMPT
    )

    await message.answer(f"📄 Ваше резюме:\n\n{result}", reply_markup=end_session_keyboard())
    await state.clear()