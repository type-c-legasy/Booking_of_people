from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

from app.employees.dao import EmployeeDAO
from app.lateness.dao import LatenessDAO
from app.auth.security import get_password_hash

router = APIRouter(prefix="/employees", tags=["Сотрудники"])

class SEmployeeCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    profession: str

@router.get("/")
async def get_all_employees():
    employees = await EmployeeDAO.find_all()
    return [
        {
            "id": emp.id,
            "email": emp.email,
            "first_name": emp.first_name,
            "last_name": emp.last_name,
            "profession": emp.profession,
        }
        for emp in employees
    ]

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_employee(data: SEmployeeCreate):
    existing = await EmployeeDAO.find_one_or_none(email=data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Сотрудник с таким email уже существует."
        )

    await EmployeeDAO.add(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        profession=data.profession,
    )
    return {
        "status": "created",
        "message": f"Сотрудник {data.first_name} {data.last_name} успешно добавлен."
    }

@router.delete("/{employee_id}", status_code=status.HTTP_200_OK)
async def delete_employee(employee_id: int):
    employee = await EmployeeDAO.find_one_or_none(id=employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сотрудник не найден."
        )

    await LatenessDAO.delete(employee_id=employee_id)
    await EmployeeDAO.delete(id=employee_id)

    return {
        "status": "deleted",
        "message": f"Сотрудник {employee.first_name} {employee.last_name} успешно удален."
    }
