from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import Command
from database import db
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from datetime import datetime
import io
import os

router = Router()

def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    from config import ADMIN_IDS
    return user_id in ADMIN_IDS or user_id == 935795577

@router.message(F.text == "📥 Excel yuklab olish")
async def download_excel(message: Message):
    # Check if user is admin
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    try:
        # Get all applications
        applications = await db.get_all_applications()
        
        if not applications:
            await message.answer("📊 Hozircha arizalar mavjud emas!")
            return
        
        # Create Excel workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Ishga arizalar"
        
        # Define headers
        headers = [
            "ID", "Telegram ID", "Ism Familya", "Tug'ilgan sana", "Kasb",
            "Manzil", "Telefon", "Avtomobil", "Oldingi ish", "Ma'lumot",
            "Sudlangan", "Oilali", "Kutilayotgan maosh", "Ariza sanasi"
        ]
        
        # Style for headers
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Write headers
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Write data
        for row, app in enumerate(applications, 2):
            ws.cell(row=row, column=1, value=app['id'])
            ws.cell(row=row, column=2, value=app['telegram_id'])
            ws.cell(row=row, column=3, value=app['full_name'])
            ws.cell(row=row, column=4, value=app['birth_date'])
            ws.cell(row=row, column=5, value=app['profession'])
            ws.cell(row=row, column=6, value=app['address'])
            ws.cell(row=row, column=7, value=app['phone_number'])
            ws.cell(row=row, column=8, value="Ha" if app['has_car'] else "Yo'q")
            ws.cell(row=row, column=9, value=app['previous_work'] or "")
            ws.cell(row=row, column=10, value=app['education'])
            ws.cell(row=row, column=11, value="Ha" if app['has_conviction'] else "Yo'q")
            ws.cell(row=row, column=12, value="Ha" if app['is_married'] else "Yo'q")
            ws.cell(row=row, column=13, value=app['expected_salary'])
            ws.cell(row=row, column=14, value=app['created_at'].strftime('%d.%m.%Y %H:%M'))
        
        # Auto-adjust column widths
        for col in range(1, len(headers) + 1):
            column_letter = get_column_letter(col)
            max_length = 0
            
            for row in range(1, len(applications) + 2):
                cell_value = ws[f"{column_letter}{row}"].value
                if cell_value:
                    max_length = max(max_length, len(str(cell_value)))
            
            # Set minimum width and add some padding
            adjusted_width = min(max(max_length + 2, 10), 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save to bytes
        excel_buffer = io.BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)
        
        # Generate filename with current date
        current_date = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ishga_arizalar_{current_date}.xlsx"
        
        # Create BufferedInputFile from BytesIO
        input_file = BufferedInputFile(
            file=excel_buffer.getvalue(),
            filename=filename
        )
        
        # Send file
        await message.answer_document(
            document=input_file,
            caption=f"📊 Ishga arizalar ro'yxati\n\n"
                   f"📅 Yaratilgan: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
                   f"📝 Jami arizalar: {len(applications)}"
        )
        
    except Exception as e:
        await message.answer(f"❌ Excel fayl yaratishda xatolik: {str(e)}")
