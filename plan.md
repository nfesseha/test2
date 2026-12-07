# University Laboratory Equipment Booking System

## 1. Database Design

This section describes the main entities, their attributes, and how they support the system.

### 1.1 User Management

#### `users`

Stores login credentials and account-level information for all system users.

| Attribute | Description |
|---|---|
| `email` | Unique email address |
| `password_hash` | Hashed password |
| `role` | User role: `manager`, `technician`, or `student` |
| `is_active` | Whether the account is active |
| `must_change_password` | Whether the user must change their password |
| `last_login_at` | Timestamp of the last login |
| `updated_at` | Last update timestamp |

#### `study_programs`

| Attribute | Description |
|---|---|
| `name` | Unique study-program name |
| `degree_level` | `bachelor` or `master` |

#### `laboratories`

| Attribute | Description |
|---|---|
| `name` | Unique laboratory name |
| `location` | Laboratory location |

#### `students`

Stores student-specific profile information.

| Attribute | Description |
|---|---|
| `user_id` | FK to `users`; unique |
| `matriculation_number` | Unique student number |
| `last_name` | Student's last name |
| `first_name` | Student's first name |
| `study_program_id` | FK to `study_programs` |
| `photo_path` | Path to the student's photo |

#### `technicians`

Stores technician-specific profile information.

| Attribute | Description |
|---|---|
| `user_id` | FK to `users`; unique |
| `employee_number` | Unique employee number |
| `last_name` | Technician's last name |
| `first_name` | Technician's first name |
| `laboratory_id` | FK to `laboratories` |
| `photo_path` | Path to the technician's photo |

#### `managers`

Stores manager-specific profile information.

| Attribute | Description |
|---|---|
| `user_id` | FK to `users`; unique |
| `employee_number` | Unique employee number |
| `last_name` | Manager's last name |
| `first_name` | Manager's first name |

### 1.2 Equipment Management

The design separates an equipment **type** (the product/model) from an equipment **unit** (a specific physical item).

#### `equipment_categories`

| Attribute | Description |
|---|---|
| `name` | Unique category name |

#### `equipment_types`

Represents an equipment product or model.

| Attribute | Description |
|---|---|
| `category_id` | FK to `equipment_categories` |
| `name` | Equipment type name |
| `manufacturer` | Manufacturer |
| `model_number` | Unique model number |
| `description` | Description of the equipment |
| `specs` | Technical specifications stored as JSON |
| `default_loan_days` | Default loan duration |
| `requires_training` | Whether training is required before use |
| `is_active` | Whether this equipment type is active |

#### `equipment_units`

Represents each physical piece of equipment.

| Attribute | Description |
|---|---|
| `type_id` | FK to `equipment_types` |
| `serial_number` | Unique serial number |
| `asset_tag` | Unique asset tag |
| `laboratory_id` | FK to `laboratories` |
| `storage_location` | Specific storage location |
| `status` | `available`, `reserved`, `on_loan`, `in_repair`, or `out_of_service` |
| `condition` | `new`, `good`, or `worn` |
| `purchase_date` | Purchase date |
| `warranty_until` | Warranty expiry date |
| `deleted_at` | Timestamp for soft deletion; nullable |
| `updated_at` | Last update timestamp |

### 1.3 Reservations and Loans

A reservation represents equipment that has been booked but not yet handed over. A loan represents equipment that has actually been issued to a student.

#### `reservations`

| Attribute | Description |
|---|---|
| `unit_id` | FK to `equipment_units` |
| `student_id` | FK to `students` |
| `created_by_user_id` | FK to `users`; user who created the reservation |
| `status` | `active`, `fulfilled`, `cancelled`, or `expired` |
| `pickup_window_start` | Start of the pickup window |
| `pickup_window_end` | End of the pickup window |
| `planned_return_at` | Planned return date and time |
| `cancelled_at` | Cancellation timestamp; nullable |

#### `loans`

| Attribute | Description |
|---|---|
| `unit_id` | FK to `equipment_units` |
| `student_id` | FK to `students` |
| `reservation_id` | Nullable FK to `reservations` |
| `issued_by_user_id` | FK to `users`; user who issued the equipment |
| `issued_at` | Issue date and time |
| `due_at` | Return deadline |
| `returned_at` | Actual return date and time; nullable |
| `received_by_user_id` | Nullable FK to `users`; user who received the return |
| `return_condition` | `good` or `damaged`; nullable |
| `notes` | Additional notes |

### 1.4 Fines and Repairs

#### `fines`

| Attribute | Description |
|---|---|
| `loan_id` | FK to `loans` |
| `type` | `late_return` or `damage` |
| `amount` | Fine amount |
| `paid_at` | Payment timestamp; nullable |
| `waived_at` | Waiver timestamp; nullable |
| `waived_by_manager_id` | Nullable FK to `managers` |
| `reason` | Reason for the fine or waiver |

#### `repair_tickets`

| Attribute | Description |
|---|---|
| `unit_id` | FK to `equipment_units` |
| `loan_id` | Nullable FK to `loans` |
| `damage_description` | Description of the damage |
| `status` | `pending`, `repaired`, `approved`, or `unrepairable` |
| `reported_by_user_id` | FK to `users`; user who reported the damage |
| `reported_at` | Report timestamp |
| `repaired_by_user_id` | Nullable FK to `users`; user who repaired it |
| `repaired_at` | Repair timestamp; nullable |
| `approved_by_user_id` | Nullable FK to `users`; user who approved the repair |
| `unrepairable_proposed_at` | Timestamp when unrepairable status was proposed; nullable |
| `resolved_at` | Resolution timestamp; nullable |

### 1.5 Inventory and Demand Management

#### `restock_requests`

| Attribute | Description |
|---|---|
| `type_id` | FK to `equipment_types` |
| `suggested_quantity` | Suggested number of additional units |
| `reason` | Reason for the request |
| `status` | `proposed`, `approved`, `rejected`, or `fulfilled` |
| `decided_by_manager_id` | Nullable FK to `managers` |
| `decided_at` | Decision timestamp; nullable |

#### `unmet_demand`

Records requests for equipment when demand cannot be met.

| Attribute | Description |
|---|---|
| `type_id` | FK to `equipment_types` |
| `student_id` | FK to `students` |
| `requested_at` | Request timestamp |

### 1.6 System Logging

#### `audit_logs`

Stores records of important actions performed in the system.

| Attribute | Description |
|---|---|
| `actor_user_id` | FK to `users`; user who performed the action |
| `action` | Action performed |
| `entity` | Type of entity affected |
| `entity_id` | Identifier of the affected record |
| `details` | Additional details stored as JSON |

---

## 2. Database Relationships

The following table summarizes the relationships between entities.

| Relationship | Cardinality |
|---|---|
| `users` → `students` | 1 to 0..1 (depending on role) |
| `users` → `technicians` | 1 to 0..1 (depending on role) |
| `users` → `managers` | 1 to 0..1 (depending on role) |
| `study_programs` → `students` | 1 to many |
| `laboratories` → `technicians` | 1 to many |
| `laboratories` → `equipment_units` | 1 to many |
| `equipment_categories` → `equipment_types` | 1 to many |
| `equipment_types` → `equipment_units` | 1 to many |
| `equipment_types` → `restock_requests` | 1 to many |
| `equipment_types` → `unmet_demand` | 1 to many |
| `equipment_units` → `reservations` | 1 to many |
| `equipment_units` → `loans` | 1 to many |
| `equipment_units` → `repair_tickets` | 1 to many |
| `students` → `reservations` | 1 to many |
| `students` → `loans` | 1 to many |
| `students` → `unmet_demand` | 1 to many |
| `reservations` → `loans` | 1 to 0..1 |
| `loans` → `fines` | 1 to many |
| `loans` → `repair_tickets` | 1 to 0..many |
| `users` → `audit_logs` | 1 to many |

---

## 3. Status Workflows

These workflows describe the intended status transitions for the main processes.

### 3.1 Equipment Unit

```text
available → reserved → on_loan → available
                              ↓
                          in_repair
                              ↓
                          available

in_repair → out_of_service
```

### 3.2 Reservation

```text
             ┌→ fulfilled
active ──────┼→ cancelled
             └→ expired
```

### 3.3 Repair

```text
pending → repaired → approved
   └──────────────→ unrepairable
```

### 3.4 Restock Request

```text
                ┌→ approved → fulfilled
proposed ───────┤
                └→ rejected
```

---

## 4. Role-Based Access Control

The system has three roles:

- **Student** — can manage their own reservations and view their own loans and fines.
- **Technician** — handles equipment handovers, returns, inspections, repairs, and operational requests.
- **Manager** — manages users and inventory, makes administrative decisions, and views audit logs.

In the tables below:
- **Yes / No** means the action is allowed or not allowed.
- **Own** means the user's own records.
- **Any** means any user's record.
- **All** means all records.
- **For student** means the technician or manager can perform the action on behalf of a student.
- **Propose** means the technician can propose the action, but cannot make the final decision.

### 4.1 Account Management

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| Log in and change own password | Yes | Yes | Yes |
| View own profile | Yes | Yes | Yes |
| Edit names, emails, and study programs | No | No | Yes |
| Create, edit, and deactivate students | No | No | Yes |
| Create, edit, and deactivate technicians | No | No | Yes |
| Create managers | No | No | Yes |
| Reset another user's password | No | No | Yes |

### 4.2 Equipment and Inventory

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| View equipment types and availability | Yes | Yes | Yes |
| Manage categories, types, and units | No | No | Yes |
| Manage laboratories and study programs | No | No | Yes |

### 4.3 Reservations and Loans

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| Create reservation | Own | For student | For student |
| Cancel reservation | Own | Any | Any |
| View reservations | Own | All | All |
| Hand over equipment | No | Yes | Yes |
| Process return and inspection | No | Yes | Yes |
| View loans and overdue loans | Own | All | All |

### 4.4 Fines

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| View fines | Own | All | All |
| Mark fine as paid | No | Yes | Yes |
| Waive fine | No | No | Yes |

### 4.5 Damage and Repairs

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| Report damage | No | Yes | Yes |
| Mark equipment as repaired | No | Yes | Yes |
| Approve repair | No | Yes | Yes |
| Declare equipment unrepairable | No | Propose | Yes |
| View damage reports | No | Yes | Yes |

### 4.6 Restock and Audit Logs

| Action | Student | Technician | Manager |
|---|---:|---:|---:|
| View restock requests | No | Yes | Yes |
| Approve, reject, and fulfill restock requests | No | No | Yes |
| View audit log | No | No | Yes |

---

## 5. Implementation Notes and Open Design Decisions

These points should be considered when translating the plan into the actual SQL schema and application logic.

1. **Primary keys:** The original entity outline does not explicitly list primary-key attributes. Define a primary key for every table during schema implementation.
2. **Foreign keys and uniqueness:** Enforce the listed foreign-key relationships and unique constraints in the database, not only in application code.
3. **Nullable attributes:** Fields marked nullable should allow `NULL` in the database. Other fields should be made nullable only when the requirements justify it.
4. **Enumerated values:** Restrict role, status, condition, and type fields to the values listed in this plan.
5. **JSON fields:** `equipment_types.specs` and `audit_logs.details` are intended to store structured JSON data.
6. **Soft deletion:** `equipment_units.deleted_at` supports soft deletion, allowing a unit to be hidden from normal use without immediately removing its record.
7. **Role enforcement:** The application must enforce permissions on the backend. Hiding an action in the interface is not sufficient access control.
8. **User/profile consistency:** A user's role should match their profile record. The design should prevent one user from simultaneously having incompatible student, technician, and manager profiles.
9. **Equipment availability:** Define which actions and events move a unit between statuses, including how a unit enters `in_repair` and when it can return to `available`.
10. **Repair approval:** Clarify whether a repaired unit must be approved before it becomes available for reservation again.
