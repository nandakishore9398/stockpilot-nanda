from backend.app.db.dependencies import get_db

db_generator = get_db()

db = next(db_generator)

print(db)
print("Session created successfully!")

db_generator.close()

print("Session closed successfully!")