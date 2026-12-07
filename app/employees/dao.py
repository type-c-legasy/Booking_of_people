from app.dao.base import BaseDAO
from app.employees.model import Employee

class EmployeeDAO(BaseDAO):
    model = Employee
