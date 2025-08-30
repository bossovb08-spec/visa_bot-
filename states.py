from aiogram.fsm.state import State, StatesGroup

class VisaApplicationStates(StatesGroup):
    """FSM states for visa application process"""
    waiting_for_full_name = State()
    waiting_for_birth_date = State()
    waiting_for_passport_number = State()
    waiting_for_photo = State()
    waiting_for_additional_documents = State()
    waiting_for_phone_number = State()
    waiting_for_parents_info = State()
