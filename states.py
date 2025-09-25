from aiogram.fsm.state import State, StatesGroup

class Person(StatesGroup):
    name = State()
    age = State()
    city = State()

class GPTDialog(StatesGroup):
    message = State()

class TalkState(StatesGroup):
    choosing_personality = State()
    talking = State()

class QuizState(StatesGroup):
    choosing_topic = State()
    waiting_answer = State()

class RecommendationState(StatesGroup):
    choosing_category = State()
    choosing_genre = State()
    showing_recommendations = State()

class ResumeState(StatesGroup):
    waiting_name = State()
    waiting_education = State()
    waiting_experience = State()
    waiting_skills = State()
    generating = State()