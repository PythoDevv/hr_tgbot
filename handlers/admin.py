from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards import (
    get_admin_menu_keyboard, get_admin_menu_inline_keyboard,
    get_admin_management_keyboard, get_group_management_keyboard,
    get_position_management_keyboard,
)
from config import ADMIN_IDS
import asyncio

router = Router()

class AdminStates(StatesGroup):
    waiting_for_admin_id = State()
    waiting_for_admin_name = State()
    waiting_for_group_id = State()
    waiting_for_group_name = State()
    waiting_for_message = State()
    waiting_for_position_name = State()

def is_admin(user_id: int) -> bool:
    # Check if user is in config ADMIN_IDS or is the default admin
    return user_id in ADMIN_IDS or user_id == 935795577

@router.message(Command("admin"))
async def admin_menu(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await message.answer(
        "🔧 Admin paneliga xush kelibsiz!\n\n"
        "Quyidagi bo'limlardan birini tanlang:",
        reply_markup=get_admin_menu_keyboard()
    )

@router.message(F.text == "👥 Adminlar")
async def admin_management(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await message.answer(
        "👥 Admin boshqaruvi",
        reply_markup=get_admin_management_keyboard()
    )

@router.message(F.text == "📊 Guruhlar")
async def group_management(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await message.answer(
        "📊 Guruh boshqaruvi",
        reply_markup=get_group_management_keyboard()
    )

@router.callback_query(F.data == "add_admin")
async def add_admin_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "➕ Yangi admin qo'shish\n\n"
        "Adminning Telegram ID sini yuboring:"
    )
    await state.set_state(AdminStates.waiting_for_admin_id)
    await callback.answer()

@router.message(AdminStates.waiting_for_admin_id)
async def process_admin_id(message: Message, state: FSMContext):
    try:
        admin_id = int(message.text)
        await state.update_data(admin_id=admin_id)
        await message.answer("Adminning ismini yuboring:")
        await state.set_state(AdminStates.waiting_for_admin_name)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID format! Faqat raqam kiriting:")

@router.message(AdminStates.waiting_for_admin_name)
async def process_admin_name(message: Message, state: FSMContext):
    data = await state.get_data()
    admin_id = data['admin_id']
    admin_name = message.text
    
    try:
        # Add new admin
        admin = await db.add_admin(admin_id, admin_name)
        if admin:
            await message.answer(f"✅ Admin muvaffaqiyatli qo'shildi!\nID: {admin_id}\nIsm: {admin_name}")
        else:
            await message.answer(f"❌ Bu admin allaqachon mavjud!")
        
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {str(e)}")
    
    await state.clear()

@router.callback_query(F.data == "list_admins")
async def list_admins(callback: CallbackQuery):
    try:
        admins = await db.get_all_admins()
        if not admins:
            await callback.message.edit_text("📋 Adminlar ro'yxati bo'sh")
            return
        
        admin_list = "📋 Adminlar ro'yxati:\n\n"
        keyboard_buttons = []
        
        for i, admin in enumerate(admins):
            admin_list += f"{i+1}. 👤 {admin['name']} (ID: {admin['telegram_id']})\n"
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=f"❌ {admin['name']}", 
                    callback_data=f"delete_admin_{admin['telegram_id']}"
                )
            ])
        
        keyboard_buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_menu")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        
        await callback.message.edit_text(admin_list, reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

# Delete admin confirmation
@router.callback_query(F.data.startswith("delete_admin_"))
async def confirm_delete_admin(callback: CallbackQuery):
    admin_id = int(callback.data.split("_")[2])
    
    try:
        # Get admin info
        admin = await db.get_admin_by_telegram_id(admin_id)
        if not admin:
            await callback.message.edit_text("❌ Admin topilmadi!")
            return
        
        # Show confirmation
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data=f"confirm_delete_admin_{admin_id}")],
            [InlineKeyboardButton(text="❌ Yo'q", callback_data="list_admins")]
        ])
        
        await callback.message.edit_text(
            f"⚠️ Adminni o'chirishni tasdiqlaysizmi?\n\n"
            f"👤 Ism: {admin['name']}\n"
            f"🆔 ID: {admin['telegram_id']}\n\n"
            f"Bu amalni qaytarib bo'lmaydi!",
            reply_markup=keyboard
        )
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

# Confirm delete admin
@router.callback_query(F.data.startswith("confirm_delete_admin_"))
async def delete_admin_confirmed(callback: CallbackQuery):
    admin_id = int(callback.data.split("_")[3])
    
    try:
        # Get admin info before deleting
        admin = await db.get_admin_by_telegram_id(admin_id)
        if not admin:
            await callback.message.edit_text("❌ Admin topilmadi!")
            return
        
        admin_name = admin['name']
        
        # Delete admin
        result = await db.delete_admin(admin_id)
        
        if result:
            await callback.message.edit_text(f"✅ Admin '{admin_name}' muvaffaqiyatli o'chirildi!")
        else:
            await callback.message.edit_text(f"❌ Admin o'chirishda xatolik!")
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

# Delete group confirmation
@router.callback_query(F.data.startswith("delete_group_"))
async def confirm_delete_group(callback: CallbackQuery):
    group_id = int(callback.data.split("_")[2])
    
    try:
        # Get group info
        group = await db.get_group_by_telegram_id(group_id)
        if not group:
            await callback.message.edit_text("❌ Guruh topilmadi!")
            return
        
        # Show confirmation
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data=f"confirm_delete_group_{group_id}")],
            [InlineKeyboardButton(text="❌ Yo'q", callback_data="list_groups")]
        ])
        
        await callback.message.edit_text(
            f"⚠️ Guruhni o'chirishni tasdiqlaysizmi?\n\n"
            f"📊 Nom: {group['name']}\n"
            f"🆔 ID: {group['telegram_id']}\n\n"
            f"Bu amalni qaytarib bo'lmaydi!",
            reply_markup=keyboard
        )
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

# Confirm delete group
@router.callback_query(F.data.startswith("confirm_delete_group_"))
async def delete_group_confirmed(callback: CallbackQuery):
    group_id = int(callback.data.split("_")[3])
    
    try:
        # Get group info before deleting
        group = await db.get_group_by_telegram_id(group_id)
        if not group:
            await callback.message.edit_text("❌ Guruh topilmadi!")
            return
        
        group_name = group['name']
        
        # Delete group
        result = await db.delete_group(group_id)
        
        if result:
            await callback.message.edit_text(f"✅ Guruh '{group_name}' muvaffaqiyatli o'chirildi!")
        else:
            await callback.message.edit_text(f"❌ Guruh o'chirishda xatolik!")
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

@router.callback_query(F.data == "add_group")
async def add_group_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "➕ Yangi guruh qo'shish\n\n"
        "Guruhning Telegram ID sini yuboring:"
    )
    await state.set_state(AdminStates.waiting_for_group_id)
    await callback.answer()

@router.message(AdminStates.waiting_for_group_id)
async def process_group_id(message: Message, state: FSMContext):
    try:
        group_id = int(message.text)
        await state.update_data(group_id=group_id)
        await message.answer("Guruhning nomini yuboring:")
        await state.set_state(AdminStates.waiting_for_group_name)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID format! Faqat raqam kiriting:")

@router.message(AdminStates.waiting_for_group_name)
async def process_group_name(message: Message, state: FSMContext):
    data = await state.get_data()
    group_id = data['group_id']
    group_name = message.text
    
    try:
        # Add new group
        group = await db.add_group(group_id, group_name)
        if group:
            await message.answer(f"✅ Guruh muvaffaqiyatli qo'shildi!\nID: {group_id}\nNom: {group_name}")
        else:
            await message.answer(f"❌ Bu guruh allaqachon mavjud!")
        
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {str(e)}")
    
    await state.clear()

@router.callback_query(F.data == "list_groups")
async def list_groups(callback: CallbackQuery):
    try:
        groups = await db.get_all_groups()
        if not groups:
            await callback.message.edit_text("📋 Guruhlar ro'yxati bo'sh")
            return
        
        group_list = "📋 Guruhlar ro'yxati:\n\n"
        keyboard_buttons = []
        
        for i, group in enumerate(groups):
            group_list += f"{i+1}. 📊 {group['name']} (ID: {group['telegram_id']})\n"
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=f"❌ {group['name']}", 
                    callback_data=f"delete_group_{group['telegram_id']}"
                )
            ])
        
        keyboard_buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_menu")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        
        await callback.message.edit_text(group_list, reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {str(e)}")
    
    await callback.answer()

@router.message(F.text == "💼 Ish o'rinlari")
async def position_management(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    await message.answer(
        "💼 Ish o'rinlari boshqaruvi",
        reply_markup=get_position_management_keyboard()
    )

@router.callback_query(F.data == "position_management")
async def position_management_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "💼 Ish o'rinlari bo'limi\n\n"
        "Quyidagi amallardan birini tanlang:",
        reply_markup=get_position_management_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "add_position")
async def add_position_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "➕ Yangi ish o'rni qo'shish\n\n"
        "Ish o'rnining nomini yuboring:"
    )
    await state.set_state(AdminStates.waiting_for_position_name)
    await callback.answer()

@router.message(AdminStates.waiting_for_position_name)
async def process_position_name(message: Message, state: FSMContext):
    position_name = message.text.strip()
    if not position_name:
        await message.answer("❌ Ish o'rni nomi bo'sh bo'lishi mumkin emas. Qaytadan kiriting:")
        return
    try:
        position = await db.add_position(position_name)
        if position:
            await message.answer(
                f"✅ Ish o'rni muvaffaqiyatli qo'shildi!\n"
                f"Nomi: {position_name}",
                reply_markup=get_position_management_keyboard()
            )
        else:
            await message.answer("❌ Ish o'rni qo'shishda xatolik!")
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {e}")
    await state.clear()

@router.callback_query(F.data == "list_positions")
async def list_positions(callback: CallbackQuery):
    try:
        positions = await db.get_positions(active_only=False)
        if not positions:
            await callback.message.edit_text(
                "📋 Ish o'rinlari ro'yxati bo'sh",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Orqaga", callback_data="position_management")]
                ])
            )
            await callback.answer()
            return

        pos_list = "📋 Ish o'rinlari ro'yxati:\n\n"
        keyboard_buttons = []

        for i, pos in enumerate(positions):
            status = "✅" if pos['is_active'] else "❌"
            pos_list += f"{i + 1}. {status} {pos['name']} (ID: {pos['id']})\n"
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=f"🗑 {pos['name']}",
                    callback_data=f"delete_position_{pos['id']}"
                )
            ])

        keyboard_buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="position_management")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        await callback.message.edit_text(pos_list, reply_markup=keyboard)

    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")

    await callback.answer()

@router.callback_query(F.data.startswith("delete_position_"))
async def confirm_delete_position(callback: CallbackQuery):
    position_id = int(callback.data.split("_")[2])
    try:
        position = await db.get_position_by_id(position_id)
        if not position:
            await callback.message.edit_text("❌ Ish o'rni topilmadi!")
            await callback.answer()
            return

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data=f"confirm_delete_position_{position_id}")],
            [InlineKeyboardButton(text="❌ Yo'q", callback_data="list_positions")]
        ])
        await callback.message.edit_text(
            f"⚠️ Ish o'rnini o'chirishni tasdiqlaysizmi?\n\n"
            f"💼 Nom: {position['name']}\n\n"
            f"Bu amalni qaytarib bo'lmaydi!",
            reply_markup=keyboard
        )
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")
    await callback.answer()

@router.callback_query(F.data.startswith("confirm_delete_position_"))
async def delete_position_confirmed(callback: CallbackQuery):
    position_id = int(callback.data.split("_")[3])
    try:
        position = await db.get_position_by_id(position_id)
        if not position:
            await callback.message.edit_text("❌ Ish o'rni topilmadi!")
            await callback.answer()
            return

        position_name = position['name']
        await db.delete_position(position_id)
        await callback.message.edit_text(
            f"✅ Ish o'rni '{position_name}' muvaffaqiyatli o'chirildi!"
        )
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")
    await callback.answer()

@router.message(F.text == "📤 Xabar yuborish")
async def send_message_to_all(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await message.answer(
        "📤 Barcha foydalanuvchilarga xabar yuborish\n\n"
        "Yubormoqchi bo'lgan <b>har qanday xabar</b>ni yuboring:\n"
        "• 📝 Matn (HTML formatida)\n"
        "• 📷 Rasm\n"
        "• 🎥 Video\n"
        "• 📄 Hujjat\n"
        "• 🎵 Audio\n"
        "• 📍 Geolokatsiya\n\n"
    )
    await state.set_state(AdminStates.waiting_for_message)

@router.message(AdminStates.waiting_for_message)
async def process_broadcast_message(message: Message, state: FSMContext):
    try:
        users = await db.get_all_users()
        sent_count = 0
        failed_count = 0
        
        # Show progress
        progress_msg = await message.answer("📤 Xabar yuborilmoqda...\n\n⏳ 0% (0/{})".format(len(users)))
        
        for i, user in enumerate(users):
            try:
                # Copy the message with all its content
                await copy_message_to_user(message.bot, user['telegram_id'], message)
                sent_count += 1
                
                # Update progress every 10 messages
                if (i + 1) % 10 == 0 or i == len(users) - 1:
                    progress = int((i + 1) / len(users) * 100)
                    await progress_msg.edit_text(
                        f"📤 Xabar yuborilmoqda...\n\n"
                        f"⏳ {progress}% ({i + 1}/{len(users)})\n"
                        f"✅ Yuborildi: {sent_count}\n"
                        f"❌ Xatolik: {failed_count}"
                    )
                
                await asyncio.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                failed_count += 1
                continue  # Skip users who blocked the bot or other errors
        
        # Final result
        await progress_msg.edit_text(
            f"✅ Xabar yuborish yakunlandi!\n\n"
            f"📊 Natijalar:\n"
            f"✅ Muvaffaqiyatli: {sent_count}\n"
            f"❌ Xatolik: {failed_count}\n"
            f"📈 Jami: {len(users)}"
        )
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
    
    await state.clear()

def convert_telegram_formatting_to_html(text: str, entities: list = None) -> str:
    """Convert Telegram formatting entities to HTML"""
    if not text or not entities:
        return text
    
    # Sort entities by offset in reverse order to avoid index shifting
    sorted_entities = sorted(entities, key=lambda x: x.offset, reverse=True)
    
    for entity in sorted_entities:
        start = entity.offset
        end = entity.offset + entity.length
        
        if start >= len(text) or end > len(text):
            continue
            
        entity_text = text[start:end]
        
        if entity.type == "bold":
            html_text = f"<b>{entity_text}</b>"
        elif entity.type == "italic":
            html_text = f"<i>{entity_text}</i>"
        elif entity.type == "underline":
            html_text = f"<u>{entity_text}</u>"
        elif entity.type == "strikethrough":
            html_text = f"<s>{entity_text}</s>"
        elif entity.type == "code":
            html_text = f"<code>{entity_text}</code>"
        elif entity.type == "pre":
            html_text = f"<pre>{entity_text}</pre>"
        elif entity.type == "text_link":
            html_text = f'<a href="{entity.url}">{entity_text}</a>'
        elif entity.type == "spoiler":
            html_text = f"<tg-spoiler>{entity_text}</tg-spoiler>"
        else:
            continue
            
        # Replace the original text with HTML formatted text
        text = text[:start] + html_text + text[end:]
    
    return text

async def copy_message_to_user(bot, user_id: int, original_message: Message):
    """Copy any type of message to a user"""
    try:
        # Text message
        if original_message.text:
            # Convert Telegram formatting to HTML
            html_text = convert_telegram_formatting_to_html(
                original_message.text, 
                original_message.entities
            )
            await bot.send_message(
                chat_id=user_id,
                text=html_text,
                parse_mode="HTML"
            )
        
        # Photo
        elif original_message.photo:
            try:
                # Try to copy the photo using copy_message (more reliable)
                await bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=original_message.chat.id,
                    message_id=original_message.message_id
                )
            except Exception:
                # Fallback to send_photo if copy fails
                caption = original_message.caption or ""
                # Convert Telegram formatting to HTML for caption
                html_caption = convert_telegram_formatting_to_html(
                    caption, 
                    original_message.caption_entities
                )
                await bot.send_photo(
                    chat_id=user_id,
                    photo=original_message.photo[-1].file_id,
                    caption=html_caption,
                    parse_mode="HTML"
                )
        
        # Video
        elif original_message.video:
            try:
                # Try to copy the video using copy_message (more reliable)
                await bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=original_message.chat.id,
                    message_id=original_message.message_id
                )
            except Exception:
                # Fallback to send_video if copy fails
                caption = original_message.caption or ""
                # Convert Telegram formatting to HTML for caption
                html_caption = convert_telegram_formatting_to_html(
                    caption, 
                    original_message.caption_entities
                )
                await bot.send_video(
                    chat_id=user_id,
                    video=original_message.video.file_id,
                    caption=html_caption,
                    parse_mode="HTML"
                )
        
        # Document
        elif original_message.document:
            try:
                # Try to copy the document using copy_message (more reliable)
                await bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=original_message.chat.id,
                    message_id=original_message.message_id
                )
            except Exception:
                # Fallback to send_document if copy fails
                caption = original_message.caption or ""
                # Convert Telegram formatting to HTML for caption
                html_caption = convert_telegram_formatting_to_html(
                    caption, 
                    original_message.caption_entities
                )
                await bot.send_document(
                    chat_id=user_id,
                    document=original_message.document.file_id,
                    caption=html_caption,
                    parse_mode="HTML"
                )
        
        # Audio
        elif original_message.audio:
            caption = original_message.caption or ""
            # Convert Telegram formatting to HTML for caption
            html_caption = convert_telegram_formatting_to_html(
                caption, 
                original_message.caption_entities
            )
            await bot.send_audio(
                chat_id=user_id,
                audio=original_message.audio.file_id,
                caption=html_caption,
                parse_mode="HTML"
            )
        
        # Voice
        elif original_message.voice:
            caption = original_message.caption or ""
            # Convert Telegram formatting to HTML for caption
            html_caption = convert_telegram_formatting_to_html(
                caption, 
                original_message.caption_entities
            )
            await bot.send_voice(
                chat_id=user_id,
                voice=original_message.voice.file_id,
                caption=html_caption,
                parse_mode="HTML"
            )
        
        # Video note
        elif original_message.video_note:
            await bot.send_video_note(
                chat_id=user_id,
                video_note=original_message.video_note.file_id
            )
        
        # Sticker
        elif original_message.sticker:
            await bot.send_sticker(
                chat_id=user_id,
                sticker=original_message.sticker.file_id
            )
        
        # Location
        elif original_message.location:
            await bot.send_location(
                chat_id=user_id,
                latitude=original_message.location.latitude,
                longitude=original_message.location.longitude
            )
        
        # Contact
        elif original_message.contact:
            await bot.send_contact(
                chat_id=user_id,
                phone_number=original_message.contact.phone_number,
                first_name=original_message.contact.first_name,
                last_name=original_message.contact.last_name or ""
            )
        
        # Animation (GIF)
        elif original_message.animation:
            caption = original_message.caption or ""
            # Convert Telegram formatting to HTML for caption
            html_caption = convert_telegram_formatting_to_html(
                caption, 
                original_message.caption_entities
            )
            await bot.send_animation(
                chat_id=user_id,
                animation=original_message.animation.file_id,
                caption=html_caption,
                parse_mode="HTML"
            )
        
        # Poll
        elif original_message.poll:
            await bot.send_poll(
                chat_id=user_id,
                question=original_message.poll.question,
                options=[option.text for option in original_message.poll.options],
                is_anonymous=original_message.poll.is_anonymous
            )
        
        else:
            # Fallback for unsupported content
            await bot.send_message(
                chat_id=user_id,
                text="📎 Ushbu xabar turi qo'llab-quvvatlanmaydi"
            )
            
    except Exception as e:
        raise e

@router.message(F.text == "📊 Ariza ma'lumotlari")
async def show_applications_stats(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    try:
        total_applications = await db.get_applications_count()
        total_users = await db.get_users_count()
        
        stats_text = f"📊 Statistika:\n\n"
        stats_text += f"👥 Jami foydalanuvchilar: {total_users}\n"
        stats_text += f"📝 Jami arizalar: {total_applications}\n"
        
        await message.answer(stats_text)
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")

@router.callback_query(F.data == "admin_menu")
async def back_to_admin_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔧 Admin paneliga xush kelibsiz!\n\n"
        "Quyidagi bo'limlardan birini tanlang:",
        reply_markup=get_admin_menu_inline_keyboard()
    )
    await callback.answer()

# Admin menu callback handlers
@router.callback_query(F.data == "admin_management")
async def admin_management_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "👥 Adminlar bo'limi\n\n"
        "Quyidagi amallardan birini tanlang:",
        reply_markup=get_admin_management_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "group_management")
async def group_management_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "📊 Guruhlar bo'limi\n\n"
        "Quyidagi amallardan birini tanlang:",
        reply_markup=get_group_management_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "send_message")
async def send_message_callback(callback: CallbackQuery, state: FSMContext):
    await send_message_to_all(callback.message, state)
    await callback.answer()

@router.callback_query(F.data == "download_excel")
async def download_excel_callback(callback: CallbackQuery):
    # Delegate to excel handler via message text trigger simulation
    # Re-use the stats message object so send_document works
    from handlers.excel import download_excel as do_excel
    await do_excel(callback.message)
    await callback.answer()

@router.callback_query(F.data == "view_stats")
async def view_stats_callback(callback: CallbackQuery):
    await show_applications_stats(callback.message)
    await callback.answer()
