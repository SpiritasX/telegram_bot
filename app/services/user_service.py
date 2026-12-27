from app.repositories.user_repository import UserRepository
from app.config.settings import SUPERADMIN_ID
from app.config.messages import (
    ADD_ADMIN_NO_PERM, ALREADY_ADMIN, ADD_ADMIN_SUCCESS,
    ADD_STUDENT_NO_PERM, ALREADY_STUDENT, ADD_STUDENT_SUCCESS,
    REMOVE_USER_NO_PERM, REMOVE_SUPERADMIN_ERROR, REMOVE_USER_SUCCESS
)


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
        if not self.is_superadmin(requester_id):
            return ADD_ADMIN_NO_PERM
        if self.repo.is_admin(new_admin_id):
            return ALREADY_ADMIN
        self.repo.add_admin(new_admin_id)
        if not self.repo.is_student(new_admin_id):
            self.repo.add_student(new_admin_id)
        return ADD_ADMIN_SUCCESS.format(user_id=new_admin_id)

    def add_student(self, requester_id: int, new_student_id: int) -> str:
        if not self.is_admin(requester_id):
            return ADD_STUDENT_NO_PERM
        if self.repo.is_student(new_student_id):
            return ALREADY_STUDENT
        self.repo.add_student(new_student_id)
        return ADD_STUDENT_SUCCESS.format(user_id=new_student_id)

    def remove_user(self, requester_id: int, target_id: int) -> str:
        if not self.is_superadmin(requester_id):
            return REMOVE_USER_NO_PERM
        if target_id == SUPERADMIN_ID:
            return REMOVE_SUPERADMIN_ERROR
        if self.repo.is_admin(target_id):
            self.repo.remove_admin(target_id)
        if self.repo.is_student(target_id):
            self.repo.remove_student(target_id)
        return REMOVE_USER_SUCCESS.format(user_id=target_id)
