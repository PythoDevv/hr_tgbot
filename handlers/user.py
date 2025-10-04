from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards import (
    get_main_menu_keyboard, get_application_keyboard, get_conviction_keyboard,
    get_marriage_keyboard, get_confirm_keyboard, get_cancel_keyboard, get_image_skip_keyboard
)
from models import ApplicationData, validate_full_name_field, validate_birth_date_field, validate_phone_number_field, validate_expected_salary_field
import asyncio

router = Router()

class ApplicationStates(StatesGroup):
    waiting_for_full_name = State()
    waiting_for_birth_date = State()
    waiting_for_profession = State()
    waiting_for_address = State()
    waiting_for_phone = State()
    waiting_for_car = State()
    waiting_for_previous_work = State()
    waiting_for_education = State()
    waiting_for_conviction = State()
    waiting_for_marriage = State()
    waiting_for_salary = State()
    waiting_for_image = State()

@router.message(Command("start"))
async def start_command(message: Message, state: FSMContext):
    await state.clear()
    
    # Add user to database with proper error handling
    try:
        user = await db.add_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
        if user:
            print(f"✅ User added/updated: {user['first_name']} {user['last_name']}")
    except Exception as e:
        print(f"❌ Error adding user: {e}")
        # Continue with welcome message even if user creation fails
    
    await message.answer(
        "👋 Salom! HR botiga xush kelibsiz!\n\n"
        "Bu bot orqali ishga ariza berishingiz mumkin.\n\n"
        "Boshlash uchun quyidagi tugmalardan birini tanlang:",
        reply_markup=get_main_menu_keyboard()
    )

@router.message(F.text == "ℹ️ Ma'lumot")
async def info_command(message: Message):
    await message.answer(
        "ℹ️ Bot haqida ma'lumot:\n\n"
        "Bu bot orqali siz ishga ariza berishingiz mumkin.\n"
        "Ariza berish uchun quyidagi ma'lumotlar kerak bo'ladi:\n\n"
        "• Ism va familiya\n"
        "• Tug'ilgan sana\n"
        "• Kasb\n"
        "• Manzil\n"
        "• Telefon raqami\n"
        "• Shaxsiy avtomobil bor-yo'qligi\n"
        "• Oldingi ish joyi\n"
        "• Ma'lumot\n"
        "• Sudlanganlik haqida\n"
        "• Oilalik holati\n"
        "• Kutilayotgan maosh\n\n"
        "Ariza berish uchun 'Ishga ariza berish' tugmasini bosing."
    )

@router.message(F.text == "📝 Ishga ariza berish")
async def start_application(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📝 Ishga ariza berish\n\n"
        "Ariza to'ldirish jarayonini boshlaymiz.\n\n"
        "1️⃣ Ism va familiyangizni yuboring:",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(ApplicationStates.waiting_for_full_name)

@router.message(ApplicationStates.waiting_for_full_name)
async def process_full_name(message: Message, state: FSMContext):
    try:
        # Validate name using individual validation function
        validated_name = validate_full_name_field(message.text)
        await state.update_data(full_name=validated_name)
        await message.answer(
            "2️⃣ Tug'ilgan sanangizni yuboring (DD.MM.YYYY formatida):\n"
            "Masalan: 23.03.1999"
        )
        await state.set_state(ApplicationStates.waiting_for_birth_date)
    except Exception as e:
        await message.answer(f"❌ {str(e)}\n\nQaytadan ism va familiyangizni yuboring:")

@router.message(ApplicationStates.waiting_for_birth_date)
async def process_birth_date(message: Message, state: FSMContext):
    try:
        # Validate birth date using individual validation function
        validated_date = validate_birth_date_field(message.text)
        await state.update_data(birth_date=validated_date)
        await message.answer("3️⃣ Kasbingizni yuboring:")
        await state.set_state(ApplicationStates.waiting_for_profession)
    except Exception as e:
        await message.answer(f"❌ {str(e)}\n\nQaytadan tug'ilgan sanangizni yuboring (DD.MM.YYYY):")

@router.message(ApplicationStates.waiting_for_profession)
async def process_profession(message: Message, state: FSMContext):
    await state.update_data(profession=message.text)
    await message.answer("4️⃣ Manzilingizni yuboring:")
    await state.set_state(ApplicationStates.waiting_for_address)

@router.message(ApplicationStates.waiting_for_address)
async def process_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text)
    await message.answer("5️⃣ Telefon raqamingizni yuboring:\nMasalan: +998901234567, 998901234567, 901234567")
    await state.set_state(ApplicationStates.waiting_for_phone)

@router.message(ApplicationStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    try:
        # Validate phone number using individual validation function
        validated_phone = validate_phone_number_field(message.text)
        await state.update_data(phone_number=validated_phone)
        await message.answer(
            "6️⃣ Shaxsiy avtomobilingiz bormi?",
            reply_markup=get_application_keyboard()
        )
        await state.set_state(ApplicationStates.waiting_for_car)
    except Exception as e:
        await message.answer(f"❌ {str(e)}\n\nQaytadan telefon raqamingizni yuboring:")

@router.callback_query(F.data.in_(["has_car_yes", "has_car_no"]))
async def process_car(callback: CallbackQuery, state: FSMContext):
    has_car = callback.data == "has_car_yes"
    await state.update_data(has_car=has_car)
    await callback.message.edit_text("7️⃣ Oldingi ish joyingiz va qancha u yerda ishlagansiz:")
    await state.set_state(ApplicationStates.waiting_for_previous_work)
    await callback.answer()

@router.message(ApplicationStates.waiting_for_previous_work)
async def process_previous_work(message: Message, state: FSMContext):
    await state.update_data(previous_work=message.text)
    await message.answer("8️⃣ Ma'lumotingizni yuboring:")
    await state.set_state(ApplicationStates.waiting_for_education)

@router.message(ApplicationStates.waiting_for_education)
async def process_education(message: Message, state: FSMContext):
    await state.update_data(education=message.text)
    await message.answer(
        "9️⃣ Sudlanganmisiz?",
        reply_markup=get_conviction_keyboard()
    )
    await state.set_state(ApplicationStates.waiting_for_conviction)

@router.callback_query(F.data.in_(["conviction_yes", "conviction_no"]))
async def process_conviction(callback: CallbackQuery, state: FSMContext):
    has_conviction = callback.data == "conviction_yes"
    await state.update_data(has_conviction=has_conviction)
    await callback.message.edit_text(
        "🔟 Oilalikmisiz?",
        reply_markup=get_marriage_keyboard()
    )
    await state.set_state(ApplicationStates.waiting_for_marriage)
    await callback.answer()

@router.callback_query(F.data.in_(["married_yes", "married_no"]))
async def process_marriage(callback: CallbackQuery, state: FSMContext):
    is_married = callback.data == "married_yes"
    await state.update_data(is_married=is_married)
    await callback.message.edit_text("1️⃣1️⃣ Qancha maosh olishni xoxlaysiz?\nMasalan: 5,000,000-8,000,000\n\nFaqat raqamlar yuboring")
    await state.set_state(ApplicationStates.waiting_for_salary)
    await callback.answer()

@router.message(ApplicationStates.waiting_for_salary)
async def process_salary(message: Message, state: FSMContext):
    try:
        # Validate salary using individual validation function
        validated_salary = validate_expected_salary_field(message.text)
        await state.update_data(expected_salary=validated_salary)
        await message.answer(
            "1️⃣2️⃣ Rasm yuborishingiz ixtiyoriy.\n"
            "Agar rasm yubormoqchi bo'lsangiz, yuboring. Aks holda 'Tashlab ketish' tugmasini bosing.",
            reply_markup=get_image_skip_keyboard()
        )
        await state.set_state(ApplicationStates.waiting_for_image)
    except Exception as e:
        await message.answer(f"❌ {str(e)}\n\nQaytadan maosh miqdorini yuboring:")

@router.message(ApplicationStates.waiting_for_image, F.photo)
async def process_image(message: Message, state: FSMContext):
    # Save image (in real implementation, save to file system)
    photo = message.photo[-1]
    file_id = photo.file_id
    await state.update_data(image_path=file_id)
    await show_application_summary(message, state)

@router.callback_query(F.data == "skip_image")
async def skip_image_callback(callback: CallbackQuery, state: FSMContext):
    await state.update_data(image_path=None)
    await callback.message.edit_text("Rasm tashlab ketildi.")
    await show_application_summary(callback.message, state)
    await callback.answer()

@router.message(ApplicationStates.waiting_for_image)
async def handle_image_text(message: Message, state: FSMContext):
    """Handle text messages in image state - treat as skip"""
    await state.update_data(image_path=None)
    await message.answer("Rasm tashlab ketildi.")
    await show_application_summary(message, state)

async def show_application_summary(message: Message, state: FSMContext):
    data = await state.get_data()
    
    summary = "📋 Ariza ma'lumotlari:\n\n"
    summary += f"👤 Ism Familyangiz: {data['full_name']}\n"
    summary += f"📅 Tugulgan yilingiz: {data['birth_date']}\n"
    summary += f"💼 Kasbingiz: {data['profession']}\n"
    summary += f"📍 Manzilingiz: {data['address']}\n"
    summary += f"📞 Telefon nomeringiz: {data['phone_number']}\n"
    summary += f"🚗 Shaxsiy avtomobilingiz bormi?: {'Ha' if data['has_car'] else 'Yoq'}\n"
    summary += f"🏢 Oldingi ish joyingiz: {data['previous_work']}\n"
    summary += f"🎓 Malumotingiz: {data['education']}\n"
    summary += f"⚖️ Sudlanganmisiz: {'Ha' if data['has_conviction'] else 'Yoq'}\n"
    summary += f"💑 Oilalikmisiz: {'Ha' if data['is_married'] else 'Yoq'}\n"
    summary += f"💰 Qancha maosh olishni xoxlaysiz: {data['expected_salary']}\n"
    
    if data.get('image_path'):
        summary += f"📷 Rasm: Yuborilgan\n"
    
    summary += "\nArizani yuborishni tasdiqlaysizmi?"
    
    await message.answer(summary, reply_markup=get_confirm_keyboard())

@router.callback_query(F.data == "confirm_application")
async def confirm_application(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    
    try:
        # Final validation of complete application data
        try:
            app_data = ApplicationData(
                full_name=data['full_name'],
                birth_date=data['birth_date'],
                profession=data['profession'],
                address=data['address'],
                phone_number=data['phone_number'],
                has_car=data['has_car'],
                previous_work=data['previous_work'],
                education=data['education'],
                has_conviction=data['has_conviction'],
                is_married=data['is_married'],
                expected_salary=data['expected_salary'],
                image_path=data.get('image_path')
            )
        except Exception as validation_error:
            await callback.message.edit_text(
                f"❌ Ma'lumotlarda xatolik: {str(validation_error)}\n\n"
                "Iltimos, qaytadan ariza to'ldiring."
            )
            return
        
        # Get user with retry logic
        user = await db.execute_with_retry(
            "SELECT * FROM users WHERE telegram_id=$1", 
            callback.from_user.id, 
            fetchrow=True
        )
        
        if not user:
            # Try to create user if not found
            user = await db.add_user(
                telegram_id=callback.from_user.id,
                username=callback.from_user.username,
                first_name=callback.from_user.first_name,
                last_name=callback.from_user.last_name
            )
            
        if not user:
            await callback.message.edit_text("❌ Xatolik: Foydalanuvchi yaratilmadi!")
            return
        
        # Create application with retry logic using validated data
        application = await db.execute_with_retry(
            """
            INSERT INTO applications (user_id, telegram_id, full_name, birth_date, profession, 
                                    address, phone_number, has_car, previous_work, education, 
                                    has_conviction, is_married, expected_salary, image_path) 
            VALUES($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14) 
            RETURNING *
            """,
            user['id'], callback.from_user.id, app_data.full_name, app_data.birth_date, 
            app_data.profession, app_data.address, app_data.phone_number, app_data.has_car, 
            app_data.previous_work, app_data.education, app_data.has_conviction, 
            app_data.is_married, app_data.expected_salary, app_data.image_path,
            fetchrow=True
        )
        
        await callback.message.edit_text(
            "✅ Arizangiz muvaffaqiyatli yuborildi!\n\n"
            "Tez orada siz bilan bog'lanamiz."
        )
        
        # Send notification to groups
        await send_application_to_groups(callback.bot, application)
        
    except Exception as e:
        print(f"❌ Error in confirm_application: {e}")
        await callback.message.edit_text(
            "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.\n\n"
            "Agar muammo davom etsa, administrator bilan bog'laning."
        )
    
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == "cancel_application")
async def cancel_application(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "❌ Ariza bekor qilindi.\n\n"
        "Qaytadan boshlash uchun /start buyrug'ini yuboring."
    )
    await state.clear()
    await callback.answer()

async def send_application_to_groups(bot, application):
    """Send application to all configured groups with improved error handling"""
    try:
        # Get groups with retry logic
        groups = await db.execute_with_retry(
            "SELECT * FROM groups ORDER BY created_at DESC", 
            fetch=True
        )
        
        if not groups:
            print("⚠️ No groups configured for notifications")
            return
        
        # Format the application message
        message_text = f"Ism Familyangiz: {application['full_name']}\n\n"
        message_text += f"Tugulgan yilingiz: {application['birth_date']}\n\n"
        message_text += f"Kasbingiz: {application['profession']}\n\n"
        message_text += f"Manzilingiz: {application['address']}\n\n"
        message_text += f"Telefon nomeringiz: {application['phone_number']}\n\n"
        message_text += f"Shaxsiy avtomobilingiz bormi?: {'Xa' if application['has_car'] else 'Yoq'}\n\n"
        message_text += f"Oldingi ish joyingiz va qancha u yerda ishlagansiz: {application['previous_work']}\n\n"
        message_text += f"Malumotingiz: {application['education']}\n\n"
        message_text += f"Sudlanganmisiz: {'Xa' if application['has_conviction'] else 'Yoq'}\n\n"
        message_text += f"Oilalikmisiz: {'Xa' if application['is_married'] else 'Yoq'}\n\n"
        message_text += f"Qancha maosh olishni xoxlaysiz: {application['expected_salary']}"
        
        success_count = 0
        for group in groups:
            try:
                # If user has image, send photo with caption
                if application['image_path']:
                    try:
                        await bot.send_photo(
                            chat_id=group['telegram_id'], 
                            photo=application['image_path'],
                            caption=message_text
                        )
                    except Exception as e:
                        print(f"⚠️ Could not send image to group {group['telegram_id']}: {e}")
                        # Fallback to text only
                        await bot.send_message(group['telegram_id'], message_text)
                else:
                    # Send text only if no image
                    await bot.send_message(group['telegram_id'], message_text)
                
                success_count += 1
                        
            except Exception as e:
                print(f"❌ Error sending to group {group['telegram_id']}: {e}")
                continue
        
        print(f"✅ Application sent to {success_count}/{len(groups)} groups")
                
    except Exception as e:
        print(f"❌ Error in send_application_to_groups: {e}")
