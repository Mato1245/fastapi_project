import random

import bcrypt

from TodoApp.database import SessionLocal
from TodoApp.models import Users, Todos

NUM_USERS = 1000
PASSWORD = "test1234"  # same for every sample user

FIRST_NAMES = ["Amina", "James", "Li", "Sara", "Omar", "Grace", "Daniel", "Wanjiru",
               "Priya", "Tom", "Fatima", "Lucas", "Mei", "Kevin", "Zara", "Noah"]
LAST_NAMES = ["Otieno", "Smith", "Wei", "Jones", "Khan", "Brown", "Patel", "Kamau",
              "Nguyen", "Wilson", "Ali", "Taylor", "Chen", "Mwangi", "Lee", "Martin"]
TASKS = ["Buy groceries", "Pay electricity bill", "Book dentist appointment",
         "Finish FastAPI course", "Call mum", "Clean the kitchen",
         "Renew car registration", "Plan weekend trip", "Read 20 pages",
         "Go for a run", "Reply to emails", "Update CV", "Water the plants",
         "Fix bike tyre", "Prepare meeting notes", "Back up laptop"]


def fake_phone() -> str:
    return f"04{random.randint(0, 99999999):08d}"  # fake Australian mobile, e.g. 0412345678


def fill_missing_phones(db) -> int:
    # only sample users, so real accounts are never touched
    users = (
        db.query(Users)
        .filter(Users.phone_number.is_(None), Users.email.like("%@example.com"))
        .all()
    )
    for user in users:
        user.phone_number = fake_phone()
    db.commit()
    return len(users)


def seed():
    db = SessionLocal()
    try:
        if db.query(Users).filter(Users.user_name == "demo").first():
            filled = fill_missing_phones(db)  # already seeded: just add any missing phones
            print(f"Already seeded. Filled {filled} missing phone numbers.")
            return

        hashed = bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode()  # hash once, reuse

        users = []
        for i in range(NUM_USERS):
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            user_name = "demo" if i == 0 else f"user{i:04d}"  # demo, user0001 ... user0999
            users.append(Users(
                user_name=user_name,
                first_name="Demo" if i == 0 else first,
                last_name="User" if i == 0 else last,
                email=f"{user_name}@example.com",  # unique for every user
                phone_number=fake_phone(),
                role="user",
                hashed_password=hashed,
                is_active=True,
            ))
        db.add_all(users)
        db.flush()  # gives every user an id

        todos = []
        for user in users:
            for title in random.sample(TASKS, k=random.randint(2, 8)):
                todos.append(Todos(
                    title=title,
                    description=f"{title} this week",
                    priority=random.randint(1, 5),
                    complete=random.choice([True, False]),
                    owner_id=user.id,
                ))
        db.add_all(todos)

        db.commit()
        print(f"Added {len(users)} users and {len(todos)} tasks.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()