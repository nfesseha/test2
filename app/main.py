from datetime import datetime, timedelta
import os
import jwt
from pwdlib import PasswordHash
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models, schemas

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Laboratory Equipment Booking API", version="1.0")
password_hash = PasswordHash.recommended()
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")
SECRET_KEY = os.getenv("SECRET_KEY", "local-development-key-change-before-deployment")


def token_for(user):
    return jwt.encode({"sub": str(user.user_id), "exp": datetime.utcnow() + timedelta(hours=8)}, SECRET_KEY, algorithm="HS256")


def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    try:
        user_id = int(jwt.decode(token, SECRET_KEY, algorithms=["HS256"])["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(models.User, user_id)
    if not user or not user.is_active:
        raise HTTPException(401, "Account is inactive or missing")
    return user


def allow(*roles):
    def check(user=Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(403, "You do not have permission")
        return user
    return check


def log(db, user, action, entity, entity_id):
    db.add(models.AuditLog(actor_user_id=user.user_id, action=action, entity=entity, entity_id=entity_id, details={}))


@app.get("/")
def home():
    return {"message": "Laboratory Equipment Booking API", "docs": "/docs"}


@app.post("/auth/login")
def login(data: schemas.Login, db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(email=data.email).first()
    if not user or not password_hash.verify(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(403, "Account is inactive")
    user.last_login_at = datetime.utcnow()
    db.commit()
    return {"access_token": token_for(user), "token_type": "bearer", "user": schemas.UserOut.model_validate(user)}


@app.get("/users/me", response_model=schemas.UserOut)
def profile(user=Depends(current_user)):
    return user


@app.post("/auth/change-password")
def change_password(data: schemas.PasswordChange, db: Session = Depends(get_db), user=Depends(current_user)):
    if not password_hash.verify(data.current_password, user.password_hash):
        raise HTTPException(400, "Current password is incorrect")
    user.password_hash = password_hash.hash(data.new_password)
    user.must_change_password = False
    db.commit()
    return {"message": "Password changed"}


@app.post("/users", response_model=schemas.UserOut)
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    roles = {"manager", "laboratory_technician", "maintenance_technician", "student"}
    if data.role not in roles:
        raise HTTPException(400, "Invalid role")
    if db.query(models.User).filter_by(email=data.email).first():
        raise HTTPException(409, "Email already exists")
    item = models.User(email=data.email, password_hash=password_hash.hash(data.password), role=data.role)
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "user", item.user_id); db.commit()
    return item


@app.get("/equipment")
def equipment(db: Session = Depends(get_db), user=Depends(current_user)):
    result = []
    for item in db.query(models.EquipmentType).filter_by(is_active=True).all():
        total = db.query(models.EquipmentUnit).filter_by(type_id=item.type_id, deleted_at=None).count()
        available = db.query(models.EquipmentUnit).filter_by(type_id=item.type_id, status="available", deleted_at=None).count()
        result.append({"type_id": item.type_id, "name": item.name, "manufacturer": item.manufacturer,
                       "model_number": item.model_number, "description": item.description, "specs": item.specs,
                       "default_loan_days": item.default_loan_days, "requires_training": item.requires_training,
                       "total_units": total, "available_units": available})
    return result


@app.get("/equipment/units")
def units(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.EquipmentUnit).filter_by(deleted_at=None).all()


@app.post("/equipment/categories")
def create_category(data: schemas.CategoryCreate, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    item = models.EquipmentCategory(name=data.name)
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "equipment_category", item.category_id); db.commit()
    return item


@app.post("/equipment/types")
def create_type(data: schemas.EquipmentTypeCreate, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    if not db.get(models.EquipmentCategory, data.category_id):
        raise HTTPException(404, "Category not found")
    item = models.EquipmentType(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "equipment_type", item.type_id); db.commit()
    return item


@app.post("/equipment/units")
def create_unit(data: schemas.EquipmentUnitCreate, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    if not db.get(models.EquipmentType, data.type_id) or not db.get(models.Laboratory, data.laboratory_id):
        raise HTTPException(404, "Equipment type or laboratory not found")
    item = models.EquipmentUnit(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "equipment_unit", item.unit_id); db.commit()
    return item


@app.post("/reservations")
def reserve(data: schemas.ReservationCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    if user.role == "student":
        student = db.query(models.Student).filter_by(user_id=user.user_id).first()
        if not student or student.student_id != data.student_id:
            raise HTTPException(403, "Students can only reserve for themselves")
    elif user.role not in {"manager", "laboratory_technician"}:
        raise HTTPException(403, "You cannot create reservations")
    if not (data.pickup_window_start < data.pickup_window_end < data.planned_return_at):
        raise HTTPException(400, "Reservation dates must be in chronological order")
    if not db.get(models.Student, data.student_id):
        raise HTTPException(404, "Student not found")
    unit = db.query(models.EquipmentUnit).filter_by(
        type_id=data.type_id, status="available", deleted_at=None
    ).first()
    if not unit:
        raise HTTPException(409, "No available units of this equipment type")
    item = models.Reservation(
        unit_id=unit.unit_id, student_id=data.student_id,
        created_by_user_id=user.user_id,
        pickup_window_start=data.pickup_window_start,
        pickup_window_end=data.pickup_window_end,
        planned_return_at=data.planned_return_at
    )
    unit.status = "reserved"
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "reservation", item.reservation_id); db.commit()
    return item


@app.get("/reservations")
def reservations(db: Session = Depends(get_db), user=Depends(current_user)):
    query = db.query(models.Reservation)
    if user.role == "student":
        student = db.query(models.Student).filter_by(user_id=user.user_id).first()
        return query.filter_by(student_id=student.student_id if student else -1).all()
    if user.role not in {"manager", "laboratory_technician"}:
        raise HTTPException(403, "You cannot view reservations")
    return query.all()


@app.patch("/reservations/{reservation_id}/cancel")
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db), user=Depends(current_user)):
    item = db.get(models.Reservation, reservation_id)
    if not item or item.status != "active":
        raise HTTPException(404, "Active reservation not found")
    if user.role == "student":
        student = db.query(models.Student).filter_by(user_id=user.user_id).first()
        if not student or item.student_id != student.student_id:
            raise HTTPException(403, "You can only cancel your own reservation")
    elif user.role not in {"manager", "laboratory_technician"}:
        raise HTTPException(403, "You cannot cancel reservations")
    item.status = "cancelled"; item.cancelled_at = datetime.utcnow()
    unit = db.get(models.EquipmentUnit, item.unit_id)
    if unit and unit.status == "reserved":
        unit.status = "available"
    db.commit(); log(db, user, "cancel", "reservation", item.reservation_id); db.commit()
    return item


@app.post("/loans/issue")
def issue_loan(reservation_id: int, db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    reservation = db.get(models.Reservation, reservation_id)
    if not reservation or reservation.status != "active":
        raise HTTPException(404, "Active reservation not found")
    unit = db.get(models.EquipmentUnit, reservation.unit_id)
    if not unit or unit.status != "reserved":
        raise HTTPException(409, "Unit is not reserved")
    item = models.Loan(unit_id=unit.unit_id, student_id=reservation.student_id,
                       reservation_id=reservation.reservation_id, issued_by_user_id=user.user_id,
                       due_at=reservation.planned_return_at)
    reservation.status = "fulfilled"; unit.status = "on_loan"
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "issue", "loan", item.loan_id); db.commit()
    return item


@app.get("/loans")
def loans(db: Session = Depends(get_db), user=Depends(current_user)):
    query = db.query(models.Loan)
    if user.role == "student":
        student = db.query(models.Student).filter_by(user_id=user.user_id).first()
        return query.filter_by(student_id=student.student_id if student else -1).all()
    if user.role not in {"manager", "laboratory_technician"}:
        raise HTTPException(403, "You cannot view loans")
    return query.all()


@app.patch("/loans/{loan_id}/return")
def return_loan(loan_id: int, condition: str = "good", notes: str = "", db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    item = db.get(models.Loan, loan_id)
    if not item or item.returned_at:
        raise HTTPException(404, "Open loan not found")
    if condition not in {"good", "damaged"}:
        raise HTTPException(400, "Condition must be good or damaged")
    item.returned_at = datetime.utcnow(); item.return_condition = condition
    item.received_by_user_id = user.user_id; item.notes = notes
    unit = db.get(models.EquipmentUnit, item.unit_id)
    unit.status = "available" if condition == "good" else "in_repair"
    unit.condition = condition
    db.commit(); log(db, user, "return", "loan", item.loan_id); db.commit()
    return item


@app.get("/fines")
def fines(db: Session = Depends(get_db), user=Depends(current_user)):
    query = db.query(models.Fine)
    if user.role == "student":
        student = db.query(models.Student).filter_by(user_id=user.user_id).first()
        ids = db.query(models.Loan.loan_id).filter_by(student_id=student.student_id if student else -1)
        return query.filter(models.Fine.loan_id.in_(ids)).all()
    if user.role not in {"manager", "laboratory_technician"}:
        raise HTTPException(403, "You cannot view fines")
    return query.all()


@app.post("/fines")
def create_fine(data: schemas.FineCreate, db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    if data.type not in {"late_return", "damage"} or not db.get(models.Loan, data.loan_id):
        raise HTTPException(400, "Invalid fine type or loan")
    item = models.Fine(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "create", "fine", item.fine_id); db.commit()
    return item


@app.patch("/fines/{fine_id}/pay")
def pay_fine(fine_id: int, db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    item = db.get(models.Fine, fine_id)
    if not item or item.waived_at:
        raise HTTPException(404, "Fine not found or already waived")
    item.paid_at = datetime.utcnow(); db.commit()
    log(db, user, "pay", "fine", item.fine_id); db.commit()
    return item


@app.patch("/fines/{fine_id}/waive")
def waive_fine(fine_id: int, reason: str, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    item = db.get(models.Fine, fine_id)
    if not item or item.paid_at:
        raise HTTPException(404, "Fine not found or already paid")
    item.waived_at = datetime.utcnow(); item.waived_by_user_id = user.user_id; item.reason = reason
    db.commit(); log(db, user, "waive", "fine", item.fine_id); db.commit()
    return item


@app.post("/repairs")
def report_damage(data: schemas.RepairCreate, db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    unit = db.get(models.EquipmentUnit, data.unit_id)
    if not unit:
        raise HTTPException(404, "Equipment unit not found")
    unit.status = "in_repair"
    item = models.RepairTicket(**data.model_dump(), reported_by_user_id=user.user_id)
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "report_damage", "repair_ticket", item.repair_ticket_id); db.commit()
    return item


@app.get("/repairs")
def repairs(db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician", "maintenance_technician"))):
    return db.query(models.RepairTicket).all()


@app.patch("/repairs/{ticket_id}/complete")
def complete_repair(ticket_id: int, outcome: str = "fixed", db: Session = Depends(get_db), user=Depends(allow("maintenance_technician"))):
    item = db.get(models.RepairTicket, ticket_id)
    if not item or item.status != "pending":
        raise HTTPException(404, "Pending repair not found")
    if outcome not in {"fixed", "unrepairable"}:
        raise HTTPException(400, "Outcome must be fixed or unrepairable")
    if outcome == "fixed":
        item.status = "awaiting_approval"
        item.repaired_by_user_id = user.user_id
        item.repaired_at = datetime.utcnow()
    else:
        item.status = "unrepairable_proposed"
        item.unrepairable_proposed_by_user_id = user.user_id
        item.unrepairable_proposed_at = datetime.utcnow()
    db.commit(); log(db, user, outcome, "repair_ticket", item.repair_ticket_id); db.commit()
    return item


@app.patch("/repairs/{ticket_id}/approve")
def approve_repair(ticket_id: int, decision: str = "fixed", db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    item = db.get(models.RepairTicket, ticket_id)
    expected_status = "awaiting_approval" if decision == "fixed" else "unrepairable_proposed"
    if not item or decision not in {"fixed", "unrepairable"} or item.status != expected_status:
        raise HTTPException(400, "Repair ticket or decision is not valid")
    unit = db.get(models.EquipmentUnit, item.unit_id)
    item.repair_approved_by_user_id = user.user_id
    item.repair_approved_at = datetime.utcnow()
    item.resolved_at = datetime.utcnow()
    if decision == "fixed":
        item.status = "approved"
        unit.status = "available"
        unit.condition = "good"
    else:
        item.status = "unrepairable"
        item.unrepairable_confirmed_by_user_id = user.user_id
        item.unrepairable_confirmed_at = datetime.utcnow()
        unit.status = "storage_room"
        unit.storage_location = "Storage room"
    db.commit(); log(db, user, decision, "repair_ticket", item.repair_ticket_id); db.commit()
    return item


@app.post("/restock-requests")
def request_restock(data: schemas.RestockCreate, db: Session = Depends(get_db), user=Depends(allow("laboratory_technician"))):
    if not db.get(models.EquipmentType, data.type_id):
        raise HTTPException(404, "Equipment type not found")
    item = models.RestockRequest(**data.model_dump(), requested_by_user_id=user.user_id)
    db.add(item); db.commit(); db.refresh(item)
    log(db, user, "request", "restock_request", item.restock_request_id); db.commit()
    return item


@app.get("/restock-requests")
def restock_requests(db: Session = Depends(get_db), user=Depends(allow("manager", "laboratory_technician"))):
    return db.query(models.RestockRequest).all()


@app.patch("/restock-requests/{request_id}/decide")
def decide_restock(request_id: int, decision: str, db: Session = Depends(get_db), user=Depends(allow("manager"))):
    item = db.get(models.RestockRequest, request_id)
    if not item or item.status != "proposed" or decision not in {"approved", "rejected"}:
        raise HTTPException(400, "Invalid request or decision")
    item.status = decision; item.decided_by_user_id = user.user_id; item.decided_at = datetime.utcnow()
    db.commit(); log(db, user, decision, "restock_request", item.restock_request_id); db.commit()
    return item


@app.get("/audit-logs")
def audit_logs(db: Session = Depends(get_db), user=Depends(allow("manager"))):
    return db.query(models.AuditLog).order_by(models.AuditLog.audit_log_id.desc()).all()
