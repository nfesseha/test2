from datetime import datetime
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class User(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class StudyProgram(Base):
    __tablename__ = "study_programs"
    study_program_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    degree_level: Mapped[str] = mapped_column(String)

class Laboratory(Base):
    __tablename__ = "laboratories"
    laboratory_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    location: Mapped[str] = mapped_column(String)

class Student(Base):
    __tablename__ = "students"
    student_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    matriculation_number: Mapped[str] = mapped_column(String, unique=True)
    last_name: Mapped[str] = mapped_column(String)
    first_name: Mapped[str] = mapped_column(String)
    study_program_id: Mapped[int] = mapped_column(ForeignKey("study_programs.study_program_id"))
    photo_path: Mapped[str | None] = mapped_column(String, nullable=True)

class LaboratoryTechnician(Base):
    __tablename__ = "laboratory_technicians"
    laboratory_technician_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    employee_number: Mapped[str] = mapped_column(String, unique=True)
    last_name: Mapped[str] = mapped_column(String)
    first_name: Mapped[str] = mapped_column(String)
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.laboratory_id"))
    photo_path: Mapped[str | None] = mapped_column(String, nullable=True)

class MaintenanceTechnician(Base):
    __tablename__ = "maintenance_technicians"
    maintenance_technician_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    employee_number: Mapped[str] = mapped_column(String, unique=True)
    last_name: Mapped[str] = mapped_column(String)
    first_name: Mapped[str] = mapped_column(String)
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.laboratory_id"))
    photo_path: Mapped[str | None] = mapped_column(String, nullable=True)

class Manager(Base):
    __tablename__ = "managers"
    manager_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    employee_number: Mapped[str] = mapped_column(String, unique=True)
    last_name: Mapped[str] = mapped_column(String)
    first_name: Mapped[str] = mapped_column(String)

class EquipmentCategory(Base):
    __tablename__ = "equipment_categories"
    category_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)

class EquipmentType(Base):
    __tablename__ = "equipment_types"
    type_id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("equipment_categories.category_id"))
    name: Mapped[str] = mapped_column(String)
    manufacturer: Mapped[str] = mapped_column(String, default="")
    model_number: Mapped[str] = mapped_column(String, unique=True)
    description: Mapped[str] = mapped_column(Text, default="")
    specs: Mapped[dict] = mapped_column(JSON, default=dict)
    default_loan_days: Mapped[int] = mapped_column(Integer, default=7)
    requires_training: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class EquipmentUnit(Base):
    __tablename__ = "equipment_units"
    unit_id: Mapped[int] = mapped_column(primary_key=True)
    type_id: Mapped[int] = mapped_column(ForeignKey("equipment_types.type_id"))
    laboratory_id: Mapped[int] = mapped_column(ForeignKey("laboratories.laboratory_id"))
    storage_location: Mapped[str] = mapped_column(String, default="")
    status: Mapped[str] = mapped_column(String, default="available")
    condition: Mapped[str] = mapped_column(String, default="good")
    purchase_date: Mapped[datetime | None] = mapped_column(Date, nullable=True)
    warranty_until: Mapped[datetime | None] = mapped_column(Date, nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Reservation(Base):
    __tablename__ = "reservations"
    reservation_id: Mapped[int] = mapped_column(primary_key=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("equipment_units.unit_id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.student_id"))
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    status: Mapped[str] = mapped_column(String, default="active")
    pickup_window_start: Mapped[datetime] = mapped_column(DateTime)
    pickup_window_end: Mapped[datetime] = mapped_column(DateTime)
    planned_return_at: Mapped[datetime] = mapped_column(DateTime)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class Loan(Base):
    __tablename__ = "loans"
    loan_id: Mapped[int] = mapped_column(primary_key=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("equipment_units.unit_id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.student_id"))
    reservation_id: Mapped[int | None] = mapped_column(ForeignKey("reservations.reservation_id"), nullable=True)
    issued_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    due_at: Mapped[datetime] = mapped_column(DateTime)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    received_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    return_condition: Mapped[str | None] = mapped_column(String, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")

class Fine(Base):
    __tablename__ = "fines"
    fine_id: Mapped[int] = mapped_column(primary_key=True)
    loan_id: Mapped[int] = mapped_column(ForeignKey("loans.loan_id"))
    type: Mapped[str] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Float)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    waived_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    waived_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    reason: Mapped[str] = mapped_column(Text, default="")

class RepairTicket(Base):
    __tablename__ = "repair_tickets"
    repair_ticket_id: Mapped[int] = mapped_column(primary_key=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("equipment_units.unit_id"))
    loan_id: Mapped[int | None] = mapped_column(ForeignKey("loans.loan_id"), nullable=True)
    damage_description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="pending")
    reported_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    reported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    repaired_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    repaired_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    repair_approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    repair_approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    unrepairable_proposed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    unrepairable_proposed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    unrepairable_confirmed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    unrepairable_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class RestockRequest(Base):
    __tablename__ = "restock_requests"
    restock_request_id: Mapped[int] = mapped_column(primary_key=True)
    type_id: Mapped[int] = mapped_column(ForeignKey("equipment_types.type_id"))
    requested_quantity: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(Text, default="")
    requested_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    status: Mapped[str] = mapped_column(String, default="proposed")
    decided_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"), nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    audit_log_id: Mapped[int] = mapped_column(primary_key=True)
    actor_user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    action: Mapped[str] = mapped_column(String)
    entity: Mapped[str] = mapped_column(String)
    entity_id: Mapped[int] = mapped_column(Integer)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
