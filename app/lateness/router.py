from datetime import datetime, time
from fastapi import APIRouter, HTTPException, Depends
from app.employees.model import Employee
from app.lateness.dao import LatenessDAO
from app.lateness.schemas import SCheckIn
from app.lateness.utils import calculate_distance_meters
from app.auth.security import get_current_employee
from app.employees.dao import EmployeeDAO

router = APIRouter(prefix="/lateness", tags=["Посещаемость и опоздания"])

OFFICE_LAT = 53.902284
OFFICE_LON = 27.561831
ALLOWED_RADIUS_METERS = 100.0
WORK_START_TIME = time(9, 0)

@router.post("/check-in")
async def check_in(data: SCheckIn):
    # 1. Ищем сотрудника по ID из запроса
    employee = await EmployeeDAO.find_one_or_none(id=data.employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")

    # 2. Проверяем геолокацию
    distance = calculate_distance_meters(
        data.latitude, data.longitude, OFFICE_LAT, OFFICE_LON
    )
    if distance > ALLOWED_RADIUS_METERS:
        raise HTTPException(
            status_code=403,
            detail=f"Вы не на рабочем месте. Расстояние до офиса: {int(distance)} м."
        )

    # 3. Проверяем время прихода
    now = datetime.now()
    work_start_dt = datetime.combine(now.date(), WORK_START_TIME)

    if now > work_start_dt:
        late_minutes = int((now - work_start_dt).total_seconds() // 60)
        await LatenessDAO.add(
            employee_id=employee.id,
            last_name=employee.last_name,
            profession=employee.profession,
            late_minutes=late_minutes
        )
        return {
            "status": "late",
            "employee": f"{employee.first_name} {employee.last_name}",
            "late_minutes": late_minutes,
            "message": f"Вы опоздали на {late_minutes} мин. Запись добавлена в таблицу опозданий."
        }

    return {
        "status": "on_time",
        "employee": f"{employee.first_name} {employee.last_name}",
        "message": "Вы пришли вовремя!"
    }

@router.get("/")
async def get_all_lateness():
    return await LatenessDAO.find_all()
