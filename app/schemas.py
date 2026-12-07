from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class Login(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    email: str
    password: str = Field(min_length=8)
    role: str

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    email: str
    role: str
    is_active: bool
    must_change_password: bool

class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)

class CategoryCreate(BaseModel):
    name: str

class EquipmentTypeCreate(BaseModel):
    category_id: int
    name: str
    manufacturer: str = ""
    model_number: str
    description: str = ""
    specs: dict = Field(default_factory=dict)
    default_loan_days: int = 7
    requires_training: bool = False

class EquipmentUnitCreate(BaseModel):
    type_id: int
    laboratory_id: int
    storage_location: str = ""
    condition: str = "good"

class ReservationCreate(BaseModel):
    type_id: int
    student_id: int
    pickup_window_start: datetime
    pickup_window_end: datetime
    planned_return_at: datetime

class FineCreate(BaseModel):
    loan_id: int
    type: str
    amount: float = Field(gt=0)
    reason: str = ""

class RepairCreate(BaseModel):
    unit_id: int
    loan_id: int | None = None
    damage_description: str

class RestockCreate(BaseModel):
    type_id: int
    requested_quantity: int = Field(gt=0)
    note: str = ""
