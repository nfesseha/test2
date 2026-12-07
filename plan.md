users
  email UNIQUE, password_hash, role (manager, technician, student),
  is_active, must_change_password, last_login_at, updated_at

study_programs
  name UNIQUE, degree_level (bachelor, master)

laboratories
  name UNIQUE, location

students
  user_id FK users UNIQUE, matriculation_number UNIQUE,
  last_name, first_name, study_program_id FK, photo_path

technicians
  user_id FK users UNIQUE, employee_number UNIQUE,
  last_name, first_name, laboratory_id FK, photo_path

managers
  user_id FK users UNIQUE, employee_number UNIQUE,
  last_name, first_name

equipment_categories
  name UNIQUE

equipment_types                       the product
  category_id FK, name, manufacturer, model_number UNIQUE,
  description, specs (JSON), default_loan_days,
  requires_training, is_active

equipment_units                       the physical piece
  type_id FK, serial_number UNIQUE, asset_tag UNIQUE,
  laboratory_id FK, storage_location,
  status (available, reserved, on_loan, in_repair, out_of_service),
  condition (new, good, worn),
  purchase_date, warranty_until, deleted_at, updated_at

reservations                          booked, not yet taken
  unit_id FK, student_id FK, created_by_user_id FK users,
  status (active, fulfilled, cancelled, expired),
  pickup_window_start, pickup_window_end, planned_return_at, cancelled_at

loans                                 actually taken
  unit_id FK, student_id FK, reservation_id FK NULLABLE,
  issued_by_user_id FK users, issued_at, due_at,
  returned_at NULLABLE, received_by_user_id FK users NULLABLE,
  return_condition (good, damaged) NULLABLE, notes

fines
  loan_id FK, type (late_return, damage), amount,
  paid_at NULLABLE, waived_at NULLABLE,
  waived_by_manager_id FK managers NULLABLE, reason

repair_tickets
  unit_id FK, loan_id FK NULLABLE, damage_description,
  status (pending, repaired, approved, unrepairable),
  reported_by_user_id FK users, reported_at,
  repaired_by_user_id FK users NULLABLE, repaired_at,
  approved_by_user_id FK users NULLABLE,
  unrepairable_proposed_at NULLABLE, resolved_at

restock_requests
  type_id FK, suggested_quantity, reason,
  status (proposed, approved, rejected, fulfilled),
  decided_by_manager_id FK managers NULLABLE, decided_at

unmet_demand
  type_id FK, student_id FK, requested_at

audit_logs
  actor_user_id FK users, action, entity, entity_id, details (JSON)




## Relationships
users 1 to 1 students, technicians or managers (by role)
study_programs 1 to many students
laboratories 1 to many technicians and equipment_units
equipment_categories 1 to many equipment_types
equipment_types 1 to many equipment_units, restock_requests, unmet_demand
equipment_units 1 to many reservations, loans, repair_tickets
students 1 to many reservations, loans, unmet_demand
reservations 1 to 0 or 1 loans
loans 1 to many fines
loans 1 to 0 or many repair_tickets
users 1 to many audit_logs


## Status flows
Unit:         available -> reserved -> on_loan -> available -> in_repair -> available -> out_of_service
Reservation:  active -> fulfilled | cancelled | expired
Repair:       pending -> repaired -> approved
              pending -> unrepairable
Restock:      proposed -> approved -> fulfilled
              proposed -> rejected


## Access Level
Action                                  Student   Technician   Manager
login, change own password              yes       yes          yes
view own profile                        yes       yes          yes
edit names, emails, programs            no        no           yes
create, edit, deactivate students       no        no           yes
create, edit, deactivate technicians    no        no           yes
create managers                         no        no           yes
reset someone's password                no        no           yes

view types and availability             yes       yes          yes
manage categories, types, units         no        no           yes
manage laboratories, programs           no        no           yes

create reservation                      own       for student  for student
cancel reservation                      own       any          any
view reservations                       own       all          all
hand over equipment                     no        yes          yes
process return and inspection           no        yes          yes
view loans and overdue loans            own       all          all

view fines                              own       all          all
mark fine paid                          no        yes          yes
waive fine                              no        no           yes

report damage                           no        yes          yes
mark repaired                           no        yes          yes
approve repair                          no        yes          yes
declare unrepairable                    no        propose      yes
view damage report                      no        yes          yes

view restock requests                   no        yes          yes
approve, reject, fulfill restock        no        no           yes
view audit log                          no        no           yes
