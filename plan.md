# University Laboratory Equipment Booking System

## 1. User Management

- **users**
  - email (UNIQUE)
  - password_hash
  - role: manager, technician, student
  - is_active
  - must_change_password
  - last_login_at
  - updated_at

- **study_programs**
  - name (UNIQUE)
  - degree_level: bachelor, master

- **laboratories**
  - name (UNIQUE)
  - location

- **students**
  - user_id (FK → users, UNIQUE)
  - matriculation_number (UNIQUE)
  - last_name
  - first_name
  - study_program_id (FK → study_programs)
  - photo_path

- **technicians**
  - user_id (FK → users, UNIQUE)
  - employee_number (UNIQUE)
  - last_name
  - first_name
  - laboratory_id (FK → laboratories)
  - photo_path

- **managers**
  - user_id (FK → users, UNIQUE)
  - employee_number (UNIQUE)
  - last_name
  - first_name

## 2. Equipment Management

- **equipment_categories**
  - name (UNIQUE)

- **equipment_types** — the product/model
  - category_id (FK → equipment_categories)
  - name
  - manufacturer
  - model_number (UNIQUE)
  - description
  - specs (JSON)
  - default_loan_days
  - requires_training
  - is_active

- **equipment_units** — the individual physical piece
  - type_id (FK → equipment_types)
  - serial_number (UNIQUE)
  - asset_tag (UNIQUE)
  - laboratory_id (FK → laboratories)
  - storage_location
  - status: available, reserved, on_loan, in_repair, out_of_service
  - condition: new, good, worn
  - purchase_date
  - warranty_until
  - deleted_at
  - updated_at

## 3. Reservations and Loans

- **reservations** — equipment booked but not yet taken
  - unit_id (FK → equipment_units)
  - student_id (FK → students)
  - created_by_user_id (FK → users)
  - status: active, fulfilled, cancelled, expired
  - pickup_window_start
  - pickup_window_end
  - planned_return_at
  - cancelled_at

- **loans** — equipment that has actually been taken
  - unit_id (FK → equipment_units)
  - student_id (FK → students)
  - reservation_id (nullable FK → reservations)
  - issued_by_user_id (FK → users)
  - issued_at
  - due_at
  - returned_at (nullable)
  - received_by_user_id (nullable FK → users)
  - return_condition: good, damaged (nullable)
  - notes

## 4. Fines and Repairs

- **fines**
  - loan_id (FK → loans)
  - type: late_return, damage
  - amount
  - paid_at (nullable)
  - waived_at (nullable)
  - waived_by_manager_id (nullable FK → managers)
  - reason

- **repair_tickets**
  - unit_id (FK → equipment_units)
  - loan_id (nullable FK → loans)
  - damage_description
  - status: pending, repaired, approved, unrepairable
  - reported_by_user_id (FK → users)
  - reported_at
  - repaired_by_user_id (nullable FK → users)
  - repaired_at (nullable)
  - approved_by_user_id (nullable FK → users)
  - unrepairable_proposed_at (nullable)
  - resolved_at (nullable)

## 5. Inventory Management

- **restock_requests**
  - type_id (FK → equipment_types)
  - suggested_quantity
  - reason
  - status: proposed, approved, rejected, fulfilled
  - decided_by_manager_id (nullable FK → managers)
  - decided_at (nullable)

### Restock process

- A restock request is created for an existing equipment type.
- The manager reviews the request and either approves or rejects it.
- If approved:
  - The new physical items are added as individual records in **equipment_units**.
  - Each new unit is linked to the relevant equipment type through type_id.
  - Each unit receives its own serial number, asset tag, laboratory, and initial status.
  - Once the new units have been added, the restock request is marked as fulfilled.

## 6. Audit Logging

- **audit_logs**
  - actor_user_id (FK → users)
  - action
  - entity
  - entity_id
  - details (JSON)

---

## 7. Relationships

- **users**
  - 1 → 0..1 students (depending on role)
  - 1 → 0..1 technicians (depending on role)
  - 1 → 0..1 managers (depending on role)
  - 1 → many audit_logs

- **study_programs**
  - 1 → many students

- **laboratories**
  - 1 → many technicians
  - 1 → many equipment_units

- **equipment_categories**
  - 1 → many equipment_types

- **equipment_types**
  - 1 → many equipment_units
  - 1 → many restock_requests

- **equipment_units**
  - 1 → many reservations
  - 1 → many loans
  - 1 → many repair_tickets

- **students**
  - 1 → many reservations
  - 1 → many loans

- **reservations**
  - 1 → 0..1 loans

- **loans**
  - 1 → many fines
  - 1 → 0..many repair_tickets

---

## 8. Status Workflows

- **Equipment unit**
  - available → reserved → on_loan → available
  - available / on_loan → in_repair
  - in_repair → available
  - in_repair → out_of_service

- **Reservation**
  - active → fulfilled
  - active → cancelled
  - active → expired

- **Repair**
  - pending → repaired → approved
  - pending → unrepairable

- **Restock request**
  - proposed → approved → fulfilled
  - proposed → rejected
  - The request is marked fulfilled after the new equipment-unit records have been added.

---

## 9. Access Levels

### Account Management

- **Log in and change own password**
  - Student: yes
  - Technician: yes
  - Manager: yes

- **View own profile**
  - Student: yes
  - Technician: yes
  - Manager: yes

- **Edit names, emails, and study programs**
  - Student: no
  - Technician: no
  - Manager: yes

- **Create, edit, and deactivate students**
  - Student: no
  - Technician: no
  - Manager: yes

- **Create, edit, and deactivate technicians**
  - Student: no
  - Technician: no
  - Manager: yes

- **Create managers**
  - Student: no
  - Technician: no
  - Manager: yes

- **Reset another user's password**
  - Student: no
  - Technician: no
  - Manager: yes

### Equipment and Inventory

- **View equipment types and availability**
  - Student: yes
  - Technician: yes
  - Manager: yes

- **Manage categories, types, and units**
  - Student: no
  - Technician: no
  - Manager: yes

- **Manage laboratories and study programs**
  - Student: no
  - Technician: no
  - Manager: yes

### Reservations and Loans

- **Create reservation**
  - Student: own
  - Technician: for student
  - Manager: for student

- **Cancel reservation**
  - Student: own
  - Technician: any
  - Manager: any

- **View reservations**
  - Student: own
  - Technician: all
  - Manager: all

- **Hand over equipment**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Process return and inspection**
  - Student: no
  - Technician: yes
  - Manager: yes

- **View loans and overdue loans**
  - Student: own
  - Technician: all
  - Manager: all

### Fines

- **View fines**
  - Student: own
  - Technician: all
  - Manager: all

- **Mark fine as paid**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Waive fine**
  - Student: no
  - Technician: no
  - Manager: yes

### Damage and Repairs

- **Report damage**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Mark equipment as repaired**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Approve repair**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Declare equipment unrepairable**
  - Student: no
  - Technician: propose
  - Manager: yes

- **View damage reports**
  - Student: no
  - Technician: yes
  - Manager: yes

### Restock and Audit Logs

- **View restock requests**
  - Student: no
  - Technician: yes
  - Manager: yes

- **Approve, reject, and fulfill restock requests**
  - Student: no
  - Technician: no
  - Manager: yes

- **View audit log**
  - Student: no
  - Technician: no
  - Manager: yes

---

## 10. Implementation Notes

- Define a primary key for every table; the original outline did not specify them.
- Enforce foreign keys and unique constraints in the database.
- Make fields nullable only where explicitly indicated or where the requirements justify it.
- Restrict role, status, condition, and type fields to the listed values.
- Store equipment_types.specs and audit_logs.details as JSON.
- Use equipment_units.deleted_at for soft deletion rather than immediately deleting equipment records.
- Enforce role permissions in the backend, not only in the user interface.
- Ensure a user's role matches their profile record and prevent incompatible profile combinations.
- Define which actions move an equipment unit between statuses, especially when it enters in_repair.
- Decide whether repair approval is required before a unit becomes available again.
