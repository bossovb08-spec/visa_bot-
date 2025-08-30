import re
from datetime import datetime
from typing import Dict, Any, Union

from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ContentType
from aiogram.exceptions import TelegramAPIError

from config import ADMIN_CHAT_ID
from states import VisaApplicationStates
from messages import *

router = Router()

def validate_date(date_string: str) -> bool:
    """Validate date format DD.MM.YYYY"""
    try:
        datetime.strptime(date_string, "%d.%m.%Y")
        return True
    except ValueError:
        return False

def validate_phone(phone_string: str) -> bool:
    """Validate phone number format"""
    # Simple regex for international phone format
    pattern = r'^\+?[1-9]\d{1,14}$'
    # Remove spaces, dashes, and parentheses for validation
    clean_phone = re.sub(r'[\s\-\(\)]', '', phone_string)
    return bool(re.match(pattern, clean_phone))

async def send_application_to_admin(bot, user_data: Dict[str, Any], user_id: int, username: Union[str, None] = None):
    """Send completed application to admin"""
    try:
        # Format user info
        user_info = f"@{username}" if username else f"ID: {user_id}"
        
        # Create application summary
        summary = f"""
🆕 <b>НОВАЯ ЗАЯВКА НА КИТАЙСКУЮ ВИЗУ</b>

👤 <b>Пользователь:</b> {user_info}

📋 <b>ДАННЫЕ ЗАЯВИТЕЛЯ:</b>

👤 <b>Полное имя:</b> {user_data.get('full_name', 'Не указано')}
📅 <b>Дата рождения:</b> {user_data.get('birth_date', 'Не указано')}
📘 <b>Номер паспорта:</b> {user_data.get('passport_number', 'Не указано')}
📞 <b>Телефон:</b> {user_data.get('phone_number', 'Не указано')}

👨‍👩‍👧‍👦 <b>Информация о родителях:</b>
{user_data.get('parents_info', 'Не указано')}

📎 <b>Дополнительные документы:</b> {'Прикреплены' if user_data.get('additional_documents') else 'Не прикреплены'}
"""

        # Send summary message
        await bot.send_message(ADMIN_CHAT_ID, summary)
        
        # Send photo if available
        if user_data.get('photo'):
            await bot.send_photo(
                ADMIN_CHAT_ID,
                user_data['photo'],
                caption="📸 <b>Фото заявителя</b>"
            )
        
        # Send additional documents if available
        if user_data.get('additional_documents'):
            for i, doc in enumerate(user_data['additional_documents'], 1):
                await bot.send_document(
                    ADMIN_CHAT_ID,
                    doc,
                    caption=f"📎 <b>Дополнительный документ #{i}</b>"
                )
                
    except TelegramAPIError as e:
        print(f"Error sending to admin: {e}")
        raise

@router.message(Command("start"))
async def cmd_start(message: Message):
    """Handle /start command"""
    await message.answer(WELCOME_MESSAGE)

@router.message(Command("apply"))
async def cmd_apply(message: Message, state: FSMContext):
    """Start visa application process"""
    await state.set_state(VisaApplicationStates.waiting_for_full_name)
    await message.answer(START_APPLICATION)

@router.message(StateFilter(VisaApplicationStates.waiting_for_full_name), F.content_type == ContentType.TEXT)
async def process_full_name(message: Message, state: FSMContext):
    """Process full name input"""
    await state.update_data(full_name=message.text)
    await state.set_state(VisaApplicationStates.waiting_for_birth_date)
    await message.answer(ASK_BIRTH_DATE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_full_name))
async def invalid_full_name(message: Message):
    """Handle invalid full name input"""
    await message.answer(SEND_TEXT_NOT_FILE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_birth_date), F.content_type == ContentType.TEXT)
async def process_birth_date(message: Message, state: FSMContext):
    """Process birth date input"""
    if not message.text or not validate_date(message.text):
        await message.answer(INVALID_DATE_FORMAT)
        return
    
    await state.update_data(birth_date=message.text)
    await state.set_state(VisaApplicationStates.waiting_for_passport_number)
    await message.answer(ASK_PASSPORT_NUMBER)

@router.message(StateFilter(VisaApplicationStates.waiting_for_birth_date))
async def invalid_birth_date(message: Message):
    """Handle invalid birth date input"""
    await message.answer(SEND_TEXT_NOT_FILE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_passport_number), F.content_type == ContentType.TEXT)
async def process_passport_number(message: Message, state: FSMContext):
    """Process passport number input"""
    await state.update_data(passport_number=message.text)
    await state.set_state(VisaApplicationStates.waiting_for_photo)
    await message.answer(ASK_PHOTO)

@router.message(StateFilter(VisaApplicationStates.waiting_for_passport_number))
async def invalid_passport_number(message: Message):
    """Handle invalid passport number input"""
    await message.answer(SEND_TEXT_NOT_FILE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_photo), F.content_type == ContentType.PHOTO)
async def process_photo(message: Message, state: FSMContext):
    """Process photo upload"""
    # Get the largest photo
    if message.photo:
        photo = message.photo[-1]
        await state.update_data(photo=photo.file_id)
    else:
        await message.answer(SEND_FILE_NOT_TEXT)
        return
    await state.set_state(VisaApplicationStates.waiting_for_additional_documents)
    await message.answer(ASK_ADDITIONAL_DOCUMENTS)

@router.message(StateFilter(VisaApplicationStates.waiting_for_photo))
async def invalid_photo(message: Message):
    """Handle invalid photo input"""
    await message.answer(SEND_FILE_NOT_TEXT)

@router.message(StateFilter(VisaApplicationStates.waiting_for_additional_documents), Command("skip"))
async def skip_additional_documents(message: Message, state: FSMContext):
    """Skip additional documents"""
    await state.set_state(VisaApplicationStates.waiting_for_phone_number)
    await message.answer(ASK_PHONE_NUMBER)

@router.message(StateFilter(VisaApplicationStates.waiting_for_additional_documents), F.content_type == ContentType.DOCUMENT)
async def process_additional_document(message: Message, state: FSMContext):
    """Process additional document upload"""
    if not message.document:
        await message.answer("❌ Документ не найден")
        return
    
    data = await state.get_data()
    documents = data.get('additional_documents', [])
    documents.append(message.document.file_id)
    await state.update_data(additional_documents=documents)
    
    await message.answer(
        f"✅ Документ получен! (Всего документов: {len(documents)})\n\n"
        "Отправьте еще один документ или введите /done чтобы продолжить."
    )

@router.message(StateFilter(VisaApplicationStates.waiting_for_additional_documents), Command("done"))
async def done_additional_documents(message: Message, state: FSMContext):
    """Finish adding additional documents"""
    await state.set_state(VisaApplicationStates.waiting_for_phone_number)
    await message.answer(ASK_PHONE_NUMBER)

@router.message(StateFilter(VisaApplicationStates.waiting_for_additional_documents))
async def invalid_additional_document(message: Message):
    """Handle invalid additional document input"""
    await message.answer(
        "📎 Пожалуйста, отправьте документ как файл или используйте команды:\n"
        "/skip - пропустить документы\n"
        "/done - закончить добавление документов"
    )

@router.message(StateFilter(VisaApplicationStates.waiting_for_phone_number), F.content_type == ContentType.TEXT)
async def process_phone_number(message: Message, state: FSMContext):
    """Process phone number input"""
    if not message.text or not validate_phone(message.text):
        await message.answer(INVALID_PHONE_FORMAT)
        return
    
    await state.update_data(phone_number=message.text)
    await state.set_state(VisaApplicationStates.waiting_for_parents_info)
    await message.answer(ASK_PARENTS_INFO)

@router.message(StateFilter(VisaApplicationStates.waiting_for_phone_number))
async def invalid_phone_number(message: Message):
    """Handle invalid phone number input"""
    await message.answer(SEND_TEXT_NOT_FILE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_parents_info), F.content_type == ContentType.TEXT)
async def process_parents_info(message: Message, state: FSMContext):
    """Process parents information input"""
    await state.update_data(parents_info=message.text)
    
    # Get all collected data
    user_data = await state.get_data()
    
    try:
        # Send application to admin
        if message.from_user:
            await send_application_to_admin(
                message.bot,
                user_data,
                message.from_user.id,
                message.from_user.username
            )
        else:
            await message.answer(ERROR_MESSAGE)
            return
        
        # Clear state
        await state.clear()
        
        # Confirm to user
        await message.answer(APPLICATION_COMPLETE)
        
    except Exception as e:
        print(f"Error processing application: {e}")
        await message.answer(ERROR_MESSAGE)

@router.message(StateFilter(VisaApplicationStates.waiting_for_parents_info))
async def invalid_parents_info(message: Message):
    """Handle invalid parents info input"""
    await message.answer(SEND_TEXT_NOT_FILE)

@router.message()
async def unknown_message(message: Message):
    """Handle unknown messages"""
    await message.answer(
        "❓ Неизвестная команда.\n\n"
        "Используйте:\n"
        "/start - начать работу с ботом\n"
        "/apply - подать заявление на визу"
    )
