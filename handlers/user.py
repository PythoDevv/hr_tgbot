from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards import (
    get_main_menu_keyboard, get_application_keyboard,
    get_confirm_keyboard, get_cancel_keyboard,
    get_positions_inline_keyboard,
)
from models import (
    ApplicationData,
    validate_full_name_field,
    validate_birth_date_field,
    validate_phone_number_field,
    validate_expected_salary_field,
)

router = Router()


class ApplicationStates(StatesGroup):
    waiting_for_position = State()
    waiting_for_full_name = State()
    waiting_for_birth_date = State()
    waiting_for_address = State()
    waiting_for_experience = State()
    waiting_for_salary = State()
    waiting_for_car = State()
    waiting_for_planned_duration = State()
    waiting_for_phone = State()


# ── /start ────────────────────────────────────────────────────────────────────

@router.message(Command("start"))
async def start_command(message: Message, state: FSMContext):
    await state.clear()

    try:
        await db.add_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
    except Exception as e:
        print(f"Error adding user: {e}")

    await message.answer(
        "Assalomu alaykum, hurmatli nomzod!\n\n"
        "Bizning <b>CERDUS MEBEL</b> jamoasiga qiziqish bildirganingiz uchun rahmat.\n\n"
        "Iltimos, quyidagi qisqa so'rovnomani diqqat bilan to'ldiring.\n\n"
        "Siz haqingizdagi ma'lumotlar bizga <b>sizga mos ish o'rnini taklif</b> qilishda yordam beradi.\n\n"
        "<b>Bot bergan savollarga javob bering.</b>\n"
        "• ⏱ So'rovnoma taxminan <b>3–5 daqiqa</b> vaqt oladi.\n\n"
        "<i>Rahmat!</i>",
        reply_markup=get_main_menu_keyboard(),
    )


# ── Info ──────────────────────────────────────────────────────────────────────

@router.message(F.text == "ℹ️ Ma'lumot")
async def info_command(message: Message):
    await message.answer(
        "ℹ️ Bot haqida ma'lumot:\n\n"
        "Bu bot orqali <b>CERDUS MEBEL</b> zavodigа ishga ariza berishingiz mumkin.\n"
        "Ariza berish uchun quyidagi ma'lumotlar kerak bo'ladi:\n\n"
        "• Ish o'rni (tanlash)\n"
        "• Ism familiya\n"
        "• Tug'ilgan sana\n"
        "• Yashash manzili\n"
        "• Sohada tajriba\n"
        "• Kutilayotgan oylik maosh\n"
        "• Shaxsiy avtomobil bor-yo'qligi\n"
        "• Fabrikada ishlash muddati\n"
        "• Telefon raqami\n\n"
        "Ariza berish uchun '📝 Ishga ariza berish' tugmasini bosing."
    )


# ── Start application ─────────────────────────────────────────────────────────

@router.message(F.text == "📝 Ishga ariza berish")
async def start_application(message: Message, state: FSMContext):
    await state.clear()

    try:
        positions = await db.get_positions(active_only=True)
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")
        return

    if not positions:
        await message.answer(
            "Hozircha bo'sh ish o'rinlari mavjud emas.\n"
            "Iltimos, keyinroq qayta urinib ko'ring."
        )
        return

    await message.answer(
        "📝 Ariza topshirish boshlandi.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer(
        "Quyidagi o'zingizga mos ish o'rinlaridan birini tanlang va kerakli formani to'ldiring.",
        reply_markup=get_positions_inline_keyboard(positions),
    )
    await state.set_state(ApplicationStates.waiting_for_position)


@router.callback_query(F.data.startswith("pos_"), ApplicationStates.waiting_for_position)
async def process_position_selection(callback: CallbackQuery, state: FSMContext):
    position_id = int(callback.data.split("_")[1])
    try:
        position = await db.get_position_by_id(position_id)
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")
        await callback.answer()
        return

    if not position:
        await callback.message.edit_text("❌ Bu ish o'rni topilmadi. Qaytadan urinib ko'ring.")
        await callback.answer()
        return

    await state.update_data(desired_position=position['name'])
    await callback.message.edit_text(
        f"✅ Tanlangan ish o'rni: <b>{position['name']}</b>\n\n"
        "1️⃣ Ism familiyangizni to'liq kiriting:\n"
        "Masalan: Aliyev Ali Valijon o'g'li",
        reply_markup=get_cancel_keyboard(),
    )
    await state.set_state(ApplicationStates.waiting_for_full_name)
    await callback.answer()


# ── Question 1: Full name ─────────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_full_name)
async def process_full_name(message: Message, state: FSMContext):
    try:
        validated = validate_full_name_field(message.text)
    except Exception as e:
        await message.answer(f"❌ {e}\n\nQaytadan ism familiyangizni kiriting:")
        return

    await state.update_data(full_name=validated)
    await message.answer(
        "2️⃣ Tug'ilgan sanangizni to'liq kiriting:\n"
        "Masalan: 15.03.1995 yil"
    )
    await state.set_state(ApplicationStates.waiting_for_birth_date)


# ── Question 2: Birth date ────────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_birth_date)
async def process_birth_date(message: Message, state: FSMContext):
    try:
        validated = validate_birth_date_field(message.text)
    except Exception as e:
        await message.answer(f"❌ {e}\n\nQaytadan tug'ilgan sanangizni kiriting (DD.MM.YYYY):")
        return

    await state.update_data(birth_date=validated)
    await message.answer(
        "3️⃣ Yashash manzilingizni to'liq kiriting:\n"
        "Masalan: Toshkent shahar, Yunusobod tumani, Yangi hayot ko'chasi, 25-uy"
    )
    await state.set_state(ApplicationStates.waiting_for_address)


# ── Question 3: Address ───────────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_address)
async def process_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await message.answer(
        "4️⃣ Shu sohada tajribangizni kiriting:\n"
        "Aynan shu sohada va qancha vaqt ishlaganingizni yozing."
    )
    await state.set_state(ApplicationStates.waiting_for_experience)


# ── Question 4: Experience ────────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_experience)
async def process_experience(message: Message, state: FSMContext):
    await state.update_data(experience=message.text.strip())
    await message.answer(
        "5️⃣ Qancha oylik kutmoqdasiz?\n"
        "Raqamda kiriting (so'm).\n"
        "Masalan: 3000000"
    )
    await state.set_state(ApplicationStates.waiting_for_salary)


# ── Question 5: Salary ────────────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_salary)
async def process_salary(message: Message, state: FSMContext):
    try:
        validated = validate_expected_salary_field(message.text)
    except Exception as e:
        await message.answer(f"❌ {e}\n\nQaytadan maosh miqdorini kiriting:")
        return

    await state.update_data(expected_salary=validated)
    await message.answer(
        "6️⃣ Shaxsiy avtomobilingiz bor yoki yo'qmi?\n"
        "Faqat Ha yoki Yo'q deb javob bering.",
        reply_markup=get_application_keyboard(),
    )
    await state.set_state(ApplicationStates.waiting_for_car)


# ── Question 6: Car (inline Ha/Yo'q) ─────────────────────────────────────────

@router.callback_query(F.data.in_(["has_car_yes", "has_car_no"]), ApplicationStates.waiting_for_car)
async def process_car(callback: CallbackQuery, state: FSMContext):
    has_car = callback.data == "has_car_yes"
    await state.update_data(has_car=has_car)
    await callback.message.edit_text(
        "7️⃣ Bizni fabrikada qancha vaqt ishlashni rejalashtiryapsiz?\n"
        "Masalan: 1 yil, 2 yil, Uzoq muddat, va h.k."
    )
    await state.set_state(ApplicationStates.waiting_for_planned_duration)
    await callback.answer()


# ── Question 7: Planned duration ─────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_planned_duration)
async def process_planned_duration(message: Message, state: FSMContext):
    await state.update_data(planned_duration=message.text.strip())
    await message.answer(
        "8️⃣ Telefon raqamingizni kiriting:\n"
        "Masalan: +998901234567 yoki 901234567"
    )
    await state.set_state(ApplicationStates.waiting_for_phone)


# ── Question 8: Phone number ──────────────────────────────────────────────────

@router.message(ApplicationStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    try:
        validated = validate_phone_number_field(message.text)
    except Exception as e:
        await message.answer(f"❌ {e}\n\nQaytadan telefon raqamingizni kiriting:")
        return

    await state.update_data(phone_number=validated)
    await show_application_summary(message, state)


# ── Summary ───────────────────────────────────────────────────────────────────

async def show_application_summary(message: Message, state: FSMContext):
    data = await state.get_data()

    has_car_text = "Ha" if data.get("has_car") else "Yo'q"

    summary = "📋 Ariza ma'lumotlari:\n\n"
    summary += f"💼 Ish o'rni: {data.get('desired_position', '—')}\n"
    summary += f"👤 Ism Familiya: {data.get('full_name', '—')}\n"
    summary += f"📅 Tug'ilgan sana: {data.get('birth_date', '—')}\n"
    summary += f"📍 Manzil: {data.get('address', '—')}\n"
    summary += f"🏢 Tajriba: {data.get('experience', '—')}\n"
    summary += f"💰 Kutilayotgan oylik: {data.get('expected_salary', '—')}\n"
    summary += f"🚗 Shaxsiy avtomobil: {has_car_text}\n"
    summary += f"⏳ Ishlash muddati: {data.get('planned_duration', '—')}\n"
    summary += f"📞 Telefon: {data.get('phone_number', '—')}\n"
    summary += "\nArizani yuborishni tasdiqlaysizmi?"

    await message.answer(summary, reply_markup=get_confirm_keyboard())


# ── Confirm ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "confirm_application")
async def confirm_application(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    try:
        # Validate via pydantic model
        try:
            app_data = ApplicationData(
                full_name=data['full_name'],
                birth_date=data['birth_date'],
                address=data['address'],
                phone_number=data['phone_number'],
                has_car=data['has_car'],
                expected_salary=data['expected_salary'],
                desired_position=data.get('desired_position'),
                experience=data.get('experience'),
                planned_duration=data.get('planned_duration'),
            )
        except Exception as validation_error:
            await callback.message.edit_text(
                f"❌ Ma'lumotlarda xatolik: {validation_error}\n\n"
                "Iltimos, qaytadan ariza to'ldiring."
            )
            await state.clear()
            await callback.answer()
            return

        # Ensure user exists
        user = await db.execute_with_retry(
            "SELECT * FROM users WHERE telegram_id=$1",
            callback.from_user.id,
            fetchrow=True,
        )
        if not user:
            user = await db.add_user(
                telegram_id=callback.from_user.id,
                username=callback.from_user.username,
                first_name=callback.from_user.first_name,
                last_name=callback.from_user.last_name,
            )
        if not user:
            await callback.message.edit_text("❌ Xatolik: Foydalanuvchi yaratilmadi!")
            await callback.answer()
            return

        # Insert application
        application = await db.add_application(
            user_id=user['id'],
            telegram_id=callback.from_user.id,
            full_name=app_data.full_name,
            birth_date=app_data.birth_date,
            address=app_data.address,
            phone_number=app_data.phone_number,
            has_car=app_data.has_car,
            expected_salary=app_data.expected_salary,
            desired_position=app_data.desired_position,
            experience=app_data.experience,
            planned_duration=app_data.planned_duration,
        )

        await callback.message.edit_text(
            "✅ Barcha ma'lumotlar qabul qilindi!\n"
            "🎉 Sizning arizangiz ko'rib chiqilmoqda."
        )

        await send_application_to_groups(
            callback.bot, application, callback.from_user.username
        )

        await callback.message.answer(
            "Asosiy menyu:", reply_markup=get_main_menu_keyboard()
        )

    except Exception as e:
        print(f"Error in confirm_application: {e}")
        await callback.message.edit_text(
            "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring."
        )

    await state.clear()
    await callback.answer()


# ── Cancel ────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "cancel_application")
async def cancel_application(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("❌ Ariza bekor qilindi.")
    await callback.message.answer(
        "Asosiy menyu:", reply_markup=get_main_menu_keyboard()
    )
    await state.clear()
    await callback.answer()


# ── Send to groups ────────────────────────────────────────────────────────────

async def send_application_to_groups(bot, application, username=None):
    """Send new application to all configured groups."""
    try:
        groups = await db.execute_with_retry(
            "SELECT * FROM groups ORDER BY created_at DESC",
            fetch=True,
        )
        if not groups:
            print("No groups configured for notifications")
            return

        has_car_text = "Ha" if application['has_car'] else "Yo'q"
        username_text = f"@{username}" if username else "yo'q"

        message_text = (
            f"<b>Yangi ariza!</b>\n\n"
            f"💼 Ish o'rni: {application.get('desired_position') or '—'}\n\n"
            f"🔗 Username: {username_text}\n\n"
            f"👤 Ism Familiya: {application['full_name']}\n\n"
            f"📅 Tug'ilgan sana: {application['birth_date']}\n\n"
            f"📍 Manzil: {application['address']}\n\n"
            f"🏢 Tajriba: {application.get('experience') or '—'}\n\n"
            f"💰 Kutilayotgan oylik: {application['expected_salary']}\n\n"
            f"🚗 Shaxsiy avtomobil: {has_car_text}\n\n"
            f"⏳ Ishlash muddati: {application.get('planned_duration') or '—'}\n\n"
            f"📞 Telefon: {application['phone_number']}"
        )

        success_count = 0
        for group in groups:
            try:
                await bot.send_message(group['telegram_id'], message_text)
                success_count += 1
            except Exception as e:
                print(f"Error sending to group {group['telegram_id']}: {e}")

        print(f"Application sent to {success_count}/{len(groups)} groups")

    except Exception as e:
        print(f"Error in send_application_to_groups: {e}")
