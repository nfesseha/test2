from getpass import getpass
from pwdlib import PasswordHash
from app.database import Base, engine, SessionLocal
from app.models import User

Base.metadata.create_all(bind=engine)
email = input("Manager email: ").strip().lower()
password = getpass("Password (at least 8 characters): ")
if len(password) < 8:
    raise SystemExit("Password must contain at least 8 characters.")
db = SessionLocal()
try:
    if db.query(User).filter_by(email=email).first():
        raise SystemExit("That email already exists.")
    db.add(User(email=email, password_hash=PasswordHash.recommended().hash(password),
                role="manager", must_change_password=False))
    db.commit()
    print("Manager created.")
finally:
    db.close()
