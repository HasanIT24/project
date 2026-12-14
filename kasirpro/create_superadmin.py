from getpass import getpass

from app import create_app
from app.extensions import db
from app.models import User


app = create_app()

with app.app_context():

    print("\n=== KASIRPRO SUPERADMIN SETUP ===\n")

    name = input("Nama Superadmin: ").strip()
    email = input("Email: ").strip().lower()

    if not name or not email:
        raise SystemExit("Nama dan email wajib diisi.")

    existing = db.session.execute(
        db.select(User).where(User.email == email)
    ).scalar_one_or_none()

    if existing:
        raise SystemExit("Email sudah terdaftar.")

    password = getpass("Password: ")
    confirm = getpass("Konfirmasi password: ")

    if len(password) < 12:
        raise SystemExit("Password minimal 12 karakter.")

    if password != confirm:
        raise SystemExit("Password tidak cocok.")

    user = User(
        name=name,
        email=email,
        platform_role="superadmin",
        status="active"
    )

    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    print("\nSuperadmin berhasil dibuat.")
    print(f"Email: {email}")