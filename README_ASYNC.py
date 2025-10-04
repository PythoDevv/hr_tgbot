# HR Telegram Bot - asyncpg Version

Bu bot ishga ariza berish va HR jarayonlarini boshqarish uchun yaratilgan. asyncpg va aiogram 3 ishlatilgan.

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
- asyncpg (asynchronous PostgreSQL driver)
- To'g'ridan-to'g'ri SQL so'rovlar

## O'rnatish

1. **Kerakli paketlarni o'rnating:**
```bash
pip install -r requirements.txt
```

2. **Ma'lumotlar bazasini sozlang:**
```bash
# PostgreSQL ma'lumotlar bazasini yarating
sudo -u postgres psql
CREATE DATABASE hr_bot_db;
CREATE USER hr_bot_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE hr_bot_db TO hr_bot_user;
\q
```

3. **Environment o'zgaruvchilarini sozlang:**
```bash
cp .env.example .env
# .env faylini tahrirlang va kerakli qiymatlarni kiriting
```

4. **Ma'lumotlar bazasini sozlang:**
```bash
python3.10 setup_asyncpg.py
```

5. **Botni ishga tushiring:**
```bash
python3.10 main.py
```

## Sozlash

`.env` faylida quyidagi o'zgaruvchilarni sozlang:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hr_bot_db
DB_USER=hr_bot_user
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

- Python 3.10+
- aiogram 3.x
- asyncpg (PostgreSQL async driver)
- openpyxl (Excel fayllar uchun)
- phonenumbers (telefon raqami validatsiyasi uchun)

## Fayl tuzilishi

```
hr_bot/
├── handlers/           # Bot handlerlari
│   ├── admin.py       # Admin funksiyalari
│   ├── user.py        # Foydalanuvchi funksiyalari
│   └── excel.py       # Excel eksport
├── database.py        # asyncpg database class
├── models.py          # Pydantic modellari
├── keyboards.py       # Klaviatura tugmalari
├── config.py          # Sozlamalar
├── main.py           # Asosiy bot fayli
├── setup_asyncpg.py  # Ma'lumotlar bazasi sozlash
├── test_asyncpg.py   # Test skripti
├── requirements.txt  # Kerakli paketlar
└── README.md         # Hujjat
```

## Test qilish

```bash
# Test qilish
python3.10 test_asyncpg.py

# Ma'lumotlar bazasini sozlash
python3.10 setup_asyncpg.py

# Botni ishga tushirish
python3.10 main.py
```

## Xususiyatlar

### Database Class
- `asyncpg` ishlatilgan
- Asynchronous operatsiyalar
- Connection pooling
- To'g'ridan-to'g'ri SQL so'rovlar

### Admin Panel
- Adminlarni qo'shish/o'chirish
- Guruhlarni boshqarish
- Xabar yuborish
- Excel eksport
- Statistika

### User Application
- To'liq ariza formasi
- Ma'lumotlar validatsiyasi
- Rasm yuklash (ixtiyoriy)
- Guruhlarga avtomatik xabar

## Yordam

Agar muammo yuz bersa:
1. `python3.10 test_asyncpg.py` ni ishga tushiring
2. Xatoliklarni tekshiring
3. Ma'lumotlar bazasi sozlamalarini tekshiring
4. Log fayllarini ko'ring

