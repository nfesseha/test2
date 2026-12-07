# University Laboratory Equipment Booking System

## 1. User Management

- **users**
  - user_id (PK)
  - email (UNIQUE)
  - password_hash
  - role: manager, laboratory_technician, maintenance_technician, student
  - is_active
  - must_change_password
  - last_login_at
  - updated_at

- **study_programs**
  - study_program_id (PK)
  - name (UNIQUE)
  - degree_level: bachelor, master

- **laboratories**
  - laboratory_id (PK)
  - name (UNIQUE)
  - location

- **students**
  - student_id (PK)
  - user_id (FK → users, UNIQUE)
  - matriculation_number (UNIQUE)
  - last_name
  - first_name
  - study_program_id (FK → study_programs)
  - photo_path

- **laboratory_technicians**
  - laboratory_technician_id (PK)
  - user_id (FK → users, UNIQUE)
  - employee_number (UNIQUE)
  - last_name
  - first_name
  - laboratory_id (FK → laboratories)
  - photo_path

- **maintenance_technicians**
  - maintenance_technician_id (PK)
  - user_id (FK → users, UNIQUE)
  - employee_number (UNIQUE)
  - last_name
  - first_name
  - laboratory_id (FK → laboratories)
  - photo_path

- **managers**
  - manager_id (PK)
  - user_id (FK → users, UNIQUE)
  - employee_number (UNIQUE)
  - last_name
  - first_name

## 2. Equipment Management

- **equipment_categories**
  - category_id (PK)
  - name (UNIQUE)

- **equipment_types** — the product/model
  - type_id (PK)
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
  - unit_id (PK) — internal identifier printed as a QR code or barcode
  - type_id (FK → equipment_types)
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
  - reservation_id (PK)
  - unit_id (FK → equipment_units)
  - student_id (FK → students)
  - created_by_user_id (FK → users)
  - status: active, fulfilled, cancelled, expired
  - pickup_window_start
  - pickup_window_end
  - planned_return_at
  - cancelled_at

- **loans** — equipment that has actually been taken
  - loan_id (PK)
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
  - fine_id (PK)
  - loan_id (FK → loans)
  - type: late_return, damage
  - amount
  - paid_at (nullable)
  - waived_at (nullable)
  - waived_by_user_id (nullable FK → users; manager role checked in Python)
  - reason

- **repair_tickets** — one record for each reported damage case
  - repair_ticket_id (PK)
  - unit_id (FK → equipment_units)
  - loan_id (nullable FK → loans)
  - damage_description
  - status: pending, repaired, approved, unrepairable_proposed, unrepairable
  - reported_by_user_id (FK → users; laboratory technician or manager role checked in Python)
  - reported_at
  - repaired_by_user_id (nullable FK → users; maintenance technician role checked in Python)
  - repaired_at (nullable)
  - repair_approved_by_user_id (nullable FK → users; laboratory technician or manager role checked in Python)
  - repair_approved_at (nullable)
  - unrepairable_proposed_by_user_id (nullable FK → users; maintenance technician role checked in Python)
  - unrepairable_proposed_at (nullable)
  - unrepairable_confirmed_by_user_id (nullable FK → users; manager role checked in Python)
  - unrepairable_confirmed_at (nullable)
  - resolved_at (nullable; set when the ticket reaches approved or unrepairable)

  **Repair workflow rules:**
  - A ticket starts as pending.
  - A Maintenance Technician records the repair, setting repaired_by_user_id and repaired_at; status becomes repaired.
  - A Laboratory Technician or Manager approves the completed repair, setting repair_approved_by_user_id and repair_approved_at; status becomes approved.
  - Alternatively, a Maintenance Technician proposes the equipment as unrepairable, setting unrepairable_proposed_by_user_id and unrepairable_proposed_at; status becomes unrepairable_proposed.
  - A Manager confirms the proposal, setting unrepairable_confirmed_by_user_id and unrepairable_confirmed_at; status becomes unrepairable.
  - The application checks the actor's actual role and the ticket's current status before each action, and updates the relevant fields and status in the same database transaction.
## 5. Inventory Management

- **restock_requests**
  - restock_request_id (PK)
  - type_id (FK → equipment_types)
  - requested_quantity
  - note
  - requested_by_user_id (FK → users; laboratory technician role checked in Python)
  - status: proposed, approved, rejected, fulfilled
  - decided_by_user_id (nullable FK → users; manager role checked in Python)
  - decided_at (nullable)

## 6. Audit Logging

- **audit_logs**
  - audit_log_id (PK)
  - actor_user_id (FK → users)
  - action
  - entity
  - entity_id
  - details (JSON)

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

- **Repair ticket**
  - pending → repaired → approved (repaired by a Maintenance Technician; approved by either a Laboratory Technician or Manager)
  - pending → unrepairable_proposed → unrepairable (proposed by a Maintenance Technician; confirmed by a Manager)

- **Restock request**
  - Laboratory Technician submits request → proposed
  - Manager approves or rejects → approved / rejected
  - After approval, the new equipment-unit records are added → fulfilled

---

## 9. Access Levels

### Student

- Log in and change own password.
- View own profile.
- View equipment types and availability.
- Create reservations for own use.
- View own reservations and cancel own reservations.
- View own loans and overdue loans.
- View own fines.

### Laboratory Technician

- Log in and change own password.
- View own profile.
- View equipment types and availability.
- Create reservations on behalf of students.
- View all reservations and cancel any reservation.
- View all loans and overdue loans.
- Hand over equipment and process returns and inspections.
- Create fines for late returns or damage.
- View all fines and mark fines as paid.
- Report damage and view damage reports.
- Request restock.
- View restock requests.
- View repair tickets and approve completed repairs.

### Maintenance Technician

- Log in and change own password.
- View own profile.
- View equipment details and repair tickets requiring maintenance.
- Inspect and diagnose reported equipment faults.
- Repair equipment and record the repair action.
- Propose equipment as unrepairable for manager confirmation.

### Manager

- Log in and change own password.
- View own profile.
- Edit names, email addresses, and study programs.
- Create, edit, and deactivate student accounts.
- Create, edit, and deactivate laboratory technician accounts.
- Create, edit, and deactivate maintenance technician accounts.
- Create, edit, and deactivate manager accounts.
- Reset another user's password.
- View equipment types and availability.
- Manage equipment categories, types, and individual units.
- Manage laboratories and study programs.
- Create reservations on behalf of students.
- View all reservations and cancel any reservation.
- Hand over equipment and process returns and inspections.
- View all loans and overdue loans.
- View all fines, mark fines as paid, and waive fines.
- Report damage and view damage reports.
- View repair tickets and oversee repair progress.
- Approve completed repairs and confirm equipment proposed as unrepairable.
- View restock requests and reject or approve and fulfill them.
- View the audit log.
