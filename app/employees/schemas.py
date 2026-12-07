from pydantic import BaseModel, Field

class SEmployeeCreate(BaseModel):
    first_name: str = Field(..., min_length=2, description="Имя сотрудника")
    last_name: str = Field(..., min_length=2, description="Фамилия сотрудника")
    profession: str = Field(..., min_length=2, description="Должность / профессия")
