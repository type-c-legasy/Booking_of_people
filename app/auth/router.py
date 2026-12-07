from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.auth.schemas import SUserRegister

from app.employees.dao import EmployeeDAO
from app.auth.security import verify_password, create_access_token, get_password_hash

router = APIRouter(prefix="/auth", tags=["Авторизация"])

# Схема для самостоятельной регистрации (без поля is_admin, чтобы никто не мог выдать себе админку)

# 1. Публичная регистрация для всех желающих
@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: SUserRegister):
    existing_user = await EmployeeDAO.find_one_or_none(email=data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже зарегистрирован"
        )

    new_employee = await EmployeeDAO.add(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        profession=data.profession,

    )

    # Сразу выдаем токен, чтобы после регистрации не нужно было отдельно логиниться
    access_token = create_access_token(data={"sub": str(new_employee.id)})
    return {
        "status": "registered",
        "access_token": access_token,
    }

# 2. Вход в систему
@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    employee = await EmployeeDAO.find_one_or_none(email=form_data.username)
    if not employee or not verify_password(form_data.password, employee.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(employee.id)})
    return {"access_token": access_token, "token_type": "bearer"}