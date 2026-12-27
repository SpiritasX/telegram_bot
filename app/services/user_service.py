from app.repositories.user_repository import UserRepository
from app.config.settings import SUPERADMIN_ID
from app.config.messages import (
    ALREADY_ADMIN, ADD_ADMIN_SUCCESS,
    ADD_STUDENT_SUCCESS,
    REMOVE_SUPERADMIN_ERROR, REMOVE_USER_SUCCESS,
    INVALID_STUDENT_ID, STUDENT_ID_TAKEN, INVALID_CODE, CODE_EXPIRED,
    ALREADY_REGISTERED, REGISTRATION_CODE_GENERATED, REMOVE_STUDENT_SUCCESS,
    STUDENT_NOT_FOUND
)
import re
import random
import string
from datetime import datetime, timedelta

REGISTRATION_CODE_EXPIRY_MINUTES = 30
VALID_PROGRAMS = {
    "RA": 240,
    "IN": 60,
    "PSI": 180
}


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def is_superadmin(self, user_id: int) -> bool:
        return user_id == SUPERADMIN_ID

    def is_admin(self, user_id: int) -> bool:
        return self.repo.is_admin(user_id)

    def is_student(self, user_id: int) -> bool:
        return self.repo.is_student(user_id)

    def add_admin(self, requester_id: int, new_admin_id: int) -> str:
        if self.repo.is_admin(new_admin_id):
            return ALREADY_ADMIN
        self.repo.add_admin(requester_id, new_admin_id)
        if not self.repo.is_student(new_admin_id):
            self.repo.add_student(new_admin_id)
        return ADD_ADMIN_SUCCESS.format(user_id=new_admin_id)

    def add_student(self, requester_id: int, student_id: str, code: str) -> str:
        student_id = student_id.upper().strip()

        match = re.match(r"^([A-Z]{2,3})\s+(\d{1,3})\/(\d{4})$", student_id)
        if not match:
            return INVALID_STUDENT_ID
        
        program, number, year = match.groups()
        number = int(number)
        year = int(year)
        
        if program not in VALID_PROGRAMS:
            return INVALID_STUDENT_ID

        current_year = datetime.now().year
        if year > current_year:
            return INVALID_STUDENT_ID

        # TODO soft check number against program
        # if number > VALID_PROGRAMS[program] * 1.1:
        #     return INVALID_STUDENT_ID

        existing_student = self.repo.get_by_student_id(student_id)
        if existing_student:
            return STUDENT_ID_TAKEN

        reg_info = self.repo.get_registration_code(code)
        if not reg_info:
            return INVALID_CODE
        
        if reg_info["expires_at"] < datetime.utcnow():
            self.repo.delete_registration_code(code)
            return CODE_EXPIRED
        
        target_telegram_id = reg_info["telegram_id"]

        if self.repo.is_student(target_telegram_id):
            user = self.repo.get_by_telegram_id(target_telegram_id)
            if user and user.student_id:
                return ALREADY_REGISTERED

        # TODO delete all codes for this user

        self.repo.add_student(target_telegram_id, student_id=student_id, added_by=requester_id)
        self.repo.delete_registration_code(code)
        
        return ADD_STUDENT_SUCCESS.format(user_id=target_telegram_id, student_id=student_id)

    def generate_registration_code(self, telegram_id: int) -> str:
        # TODO repeated code at line 86
        user = self.repo.get_by_telegram_id(telegram_id)
        if user and user.student_id:
            return ALREADY_REGISTERED

        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        expires_at = datetime.utcnow() + timedelta(minutes=REGISTRATION_CODE_EXPIRY_MINUTES)

        self.repo.delete_expired_registration_codes()
        
        self.repo.save_registration_code(code, telegram_id, expires_at)
        return REGISTRATION_CODE_GENERATED.format(code=code, minutes=REGISTRATION_CODE_EXPIRY_MINUTES)

    def remove_student_by_id(self, student_id: str) -> str:
        student_id = student_id.upper().strip()
        user = self.repo.get_by_student_id(student_id)
        if not user:
            return STUDENT_NOT_FOUND
        
        if user.role == Role.SUPERADMIN:
            return REMOVE_SUPERADMIN_ERROR
            
        self.repo.remove(user.telegram_id)
        return REMOVE_STUDENT_SUCCESS.format(student_id=student_id, user_id=user.telegram_id)

    def remove_user(self, target_id: int) -> str:
        if target_id == SUPERADMIN_ID:
            return REMOVE_SUPERADMIN_ERROR
        self.repo.remove(target_id)
        # TODO doesn't need to be successful?
        return REMOVE_USER_SUCCESS.format(user_id=target_id)
