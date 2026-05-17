from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
import re
import phonenumbers

# Individual field validation functions
def validate_full_name_field(value: str) -> str:
    """Validate full name field individually"""
    if not value or len(value.strip()) < 2:
        raise ValueError('Ism familiya kamida 2 ta harf bo\'lishi kerak')
    # if not re.match(r'^[a-zA-Zа-яА-ЯёЁ\s]+$', value):
    #     raise ValueError('Ism familiyada faqat harflar bo\'lishi kerak')
    return value.strip()

def validate_birth_date_field(value: str) -> str:
    """Validate birth date field individually"""
    # Strip trailing "yil" / "y." word that users copy from the example
    cleaned = value.strip()
    cleaned = re.sub(r'\s+(yil|y\.?)$', '', cleaned, flags=re.IGNORECASE).strip()
    try:
        # Check if date is in DD.MM.YYYY format
        datetime.strptime(cleaned, '%d.%m.%Y')
        # Check if person is at least 16 years old
        birth_year = int(cleaned.split('.')[2])  # Year is the third part in DD.MM.YYYY
        current_year = datetime.now().year
        if current_year - birth_year < 16:
            raise ValueError('Yoshingiz kamida 16 bo\'lishi kerak')
        if current_year - birth_year > 80:
            raise ValueError('Yoshingiz 80 dan katta bo\'lmasligi kerak')
        return cleaned
    except ValueError as e:
        if 'time data' in str(e):
            raise ValueError('Tug\'ilgan sana DD.MM.YYYY formatida bo\'lishi kerak (masalan: 23.03.1999)')
        raise e

def validate_phone_number_field(value: str) -> str:
    """Validate phone number field individually"""
    try:
        # Remove any spaces or special characters except +
        clean_number = re.sub(r'[^\d+]', '', value)
        
        # Handle different phone number formats
        if clean_number.startswith('+'):
            # Already has country code
            parsed_number = phonenumbers.parse(clean_number, None)
        elif clean_number.startswith('998'):
            # Has country code without +
            parsed_number = phonenumbers.parse('+' + clean_number, None)
        elif len(clean_number) == 9 and clean_number.startswith('9'):
            # Local format: 9XXXXXXXX
            parsed_number = phonenumbers.parse('+998' + clean_number, None)
        elif len(clean_number) == 12 and clean_number.startswith('998'):
            # Full format without +: 998XXXXXXXXX
            parsed_number = phonenumbers.parse('+' + clean_number, None)
        else:
            # Try to add +998 prefix
            parsed_number = phonenumbers.parse('+998' + clean_number, None)
        
        if not phonenumbers.is_valid_number(parsed_number):
            raise ValueError('Telefon raqami noto\'g\'ri')
        return phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        raise ValueError('Telefon raqami noto\'g\'ri formatda')

def validate_expected_salary_field(value: str) -> str:
    """Validate expected salary field individually"""
    # Extract numbers from salary string
    numbers = re.findall(r'\d+', value.replace('.', '').replace(',', ''))
    if not numbers:
        raise ValueError('Maosh noto\'g\'ri formatda')
    
    # Check if salary is reasonable (between 1M and 50M)
    try:
        salary_value = int(''.join(numbers))
        if salary_value < 1000000:
            raise ValueError('Maosh kamida 1,000,000 bo\'lishi kerak')
        if salary_value > 50000000:
            raise ValueError('Maosh 50,000,000 dan ko\'p bo\'lmasligi kerak')
    except ValueError as e:
        if 'Maosh' in str(e):
            raise e
        raise ValueError('Maosh noto\'g\'ri formatda')
    
    return value

class ApplicationData(BaseModel):
    full_name: str
    birth_date: str
    address: str
    phone_number: str
    has_car: bool
    expected_salary: str
    desired_position: Optional[str] = None
    experience: Optional[str] = None
    planned_duration: Optional[str] = None

    @validator('full_name')
    def validate_full_name(cls, v):
        if not v or len(v.strip()) < 2:
            raise ValueError('Ism familiya kamida 2 ta harf bo\'lishi kerak')
        return v.strip()

    @validator('birth_date')
    def validate_birth_date(cls, v):
        cleaned = re.sub(r'\s+(yil|y\.?)$', '', v.strip(), flags=re.IGNORECASE).strip()
        try:
            datetime.strptime(cleaned, '%d.%m.%Y')
            birth_year = int(cleaned.split('.')[2])
            current_year = datetime.now().year
            if current_year - birth_year < 16:
                raise ValueError('Yoshingiz kamida 16 bo\'lishi kerak')
            if current_year - birth_year > 80:
                raise ValueError('Yoshingiz 80 dan katta bo\'lmasligi kerak')
            return cleaned
        except ValueError as e:
            if 'time data' in str(e):
                raise ValueError('Tug\'ilgan sana DD.MM.YYYY formatida bo\'lishi kerak (masalan: 23.03.1999)')
            raise e

    @validator('phone_number')
    def validate_phone_number(cls, v):
        try:
            clean_number = re.sub(r'[^\d+]', '', v)
            if clean_number.startswith('+'):
                parsed_number = phonenumbers.parse(clean_number, None)
            elif clean_number.startswith('998'):
                parsed_number = phonenumbers.parse('+' + clean_number, None)
            elif len(clean_number) == 9 and clean_number.startswith('9'):
                parsed_number = phonenumbers.parse('+998' + clean_number, None)
            elif len(clean_number) == 12 and clean_number.startswith('998'):
                parsed_number = phonenumbers.parse('+' + clean_number, None)
            else:
                parsed_number = phonenumbers.parse('+998' + clean_number, None)
            if not phonenumbers.is_valid_number(parsed_number):
                raise ValueError('Telefon raqami noto\'g\'ri')
            return phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
        except Exception:
            raise ValueError('Telefon raqami noto\'g\'ri formatda')

    @validator('expected_salary')
    def validate_expected_salary(cls, v):
        return v

class AdminCreate(BaseModel):
    telegram_id: int
    name: str

class GroupCreate(BaseModel):
    telegram_id: int
    name: str

