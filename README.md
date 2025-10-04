# HR Telegram Bot

Bu bot ishga ariza berish va HR jarayonlarini boshqarish uchun yaratilgan.

## Xususiyatlar

### Foydalanuvchilar uchun:
- 📝 Ishga ariza berish
- ✅ Ma'lumotlarni to'g'ri formatda kiritish
- 📷 Rasm yuborish (ixtiyoriy)
- ℹ️ Bot haqida ma'lumot

### Adminlar uchun:
- 👥 Adminlarni boshqarish (qo'shish, o'chirish, ro'yxat)
- 📊 Guruhlarni boshqarish (qo'shish, o'chirish, ro'yxat)
- 📤 Barcha foydalanuvchilarga xabar yuborish
- 📥 Excel fayl yuklab olish
- 📊 Arizalar statistikasi

### Ma'lumotlar bazasi:
- PostgreSQL ma'lumotlar bazasi
- SQLAlchemy ORM
- Alembic migratsiyalar

## O'rnatish

1. **Kerakli paketlarni o'rnating:**
```bash
pip install -r requirements.txt
```

2. **Ma'lumotlar bazasini sozlang:**
```bash
# PostgreSQL ma'lumotlar bazasini yarating
createdb hr_bot_db
```

3. **Environment o'zgaruvchilarini sozlang:**
```bash
cp .env.example .env
# .env faylini tahrirlang va kerakli qiymatlarni kiriting
```

4. **Botni ishga tushiring:**
```bash
python main.py
```

## Sozlash

`.env` faylida quyidagi o'zgaruvchilarni sozlang:

```env
BOT_TOKEN=your_bot_token_here
DATABASE_URL=postgresql://username:password@localhost:5432/hr_bot_db
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hr_bot_db
DB_USER=postgres
DB_PASSWORD=your_password
```

## Foydalanish

### Foydalanuvchilar uchun:
1. `/start` - Botni ishga tushirish
2. "📝 Ishga ariza berish" - Yangi ariza yaratish
3. "ℹ️ Ma'lumot" - Bot haqida ma'lumot

### Adminlar uchun:
1. `/admin` - Admin paneliga kirish
2. "👥 Adminlar" - Adminlarni boshqarish
3. "📊 Guruhlar" - Guruhlarni boshqarish
4. "📤 Xabar yuborish" - Barcha foydalanuvchilarga xabar yuborish
5. "📥 Excel yuklab olish" - Arizalar ro'yxatini Excel formatida yuklab olish

## Ma'lumotlar validatsiyasi

- **Ism va familiya:** Kamida 2 ta harf, faqat harflar
- **Tug'ilgan sana:** YYYY-MM-DD formatida, 16-80 yosh oralig'ida
- **Telefon raqami:** Xalqaro formatda, avtomatik validatsiya
- **Maosh:** 1,000,000 - 50,000,000 oralig'ida

## Texnologiyalar

- Python 3.8+
- aiogram 3.x
- PostgreSQL
- SQLAlchemy
- openpyxl (Excel fayllar uchun)
- phonenumbers (telefon raqami validatsiyasi uchun)

