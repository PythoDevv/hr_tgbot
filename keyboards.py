from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Ishga ariza berish")],
            [KeyboardButton(text="ℹ️ Ma'lumot")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    return keyboard

def get_admin_menu_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👥 Adminlar"), KeyboardButton(text="📊 Guruhlar")],
            [KeyboardButton(text="📤 Xabar yuborish"), KeyboardButton(text="📥 Excel yuklab olish")],
            [KeyboardButton(text="📊 Ariza ma'lumotlari"), KeyboardButton(text="🔙 Asosiy menyu")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    return keyboard

def get_admin_menu_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Adminlar", callback_data="admin_management")],
            [InlineKeyboardButton(text="📊 Guruhlar", callback_data="group_management")],
            [InlineKeyboardButton(text="📤 Xabar yuborish", callback_data="send_message")],
            [InlineKeyboardButton(text="📥 Excel yuklab olish", callback_data="download_excel")],
            [InlineKeyboardButton(text="📊 Ariza ma'lumotlari", callback_data="view_stats")]
        ]
    )
    return keyboard

def get_admin_management_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Admin qo'shish", callback_data="add_admin")],
            [InlineKeyboardButton(text="📋 Barcha adminlar", callback_data="list_admins")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_menu")]
        ]
    )
    return keyboard

def get_group_management_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Guruh qo'shish", callback_data="add_group")],
            [InlineKeyboardButton(text="📋 Barcha guruhlar", callback_data="list_groups")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_menu")]
        ]
    )
    return keyboard

def get_application_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data="has_car_yes"),
             InlineKeyboardButton(text="❌ Yo'q", callback_data="has_car_no")],
        ]
    )
    return keyboard

def get_conviction_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data="conviction_yes"),
             InlineKeyboardButton(text="❌ Yo'q", callback_data="conviction_no")],
        ]
    )
    return keyboard

def get_marriage_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data="married_yes"),
             InlineKeyboardButton(text="❌ Yo'q", callback_data="married_no")],
        ]
    )
    return keyboard

def get_confirm_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm_application")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_application")],
        ]
    )
    return keyboard

def get_cancel_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_application")]
        ]
    )
    return keyboard

def get_image_skip_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭️ Tashlab ketish", callback_data="skip_image")]
        ]
    )
    return keyboard

