from app.database import Base, engine, SessionLocal
from app.models import User
from app.security import hash_password


# Tạo bảng database
Base.metadata.create_all(bind=engine)

db = SessionLocal()


users = [
    {
        "email": "student@gmail.com",
        "password": "Student@123",
        "role": "student"
    },
    {
        "email": "teacher@gmail.com",
        "password": "Teacher@123",
        "role": "teacher"
    },
    {
        "email": "manager@gmail.com",
        "password": "Manager@123",
        "role": "training_manager"
    },
    {
        "email": "admin@gmail.com",
        "password": "Admin@123",
        "role": "admin"
    }
]


for data in users:

    existing_user = (
        db.query(User)
        .filter(User.email == data["email"])
        .first()
    )

    if existing_user:
        print(f"{data['email']} đã tồn tại")
        continue

    user = User(
        email=data["email"],
        password=hash_password(data["password"]),
        role=data["role"],
        is_active=True
    )

    db.add(user)

    print(
        f"Đã tạo {data['role']}: "
        f"{data['email']}"
    )


db.commit()
db.close()

print("Tạo user hoàn tất!")