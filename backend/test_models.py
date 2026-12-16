from app.models.base import Base

from sqlalchemy.orm import configure_mappers

# Configure and validate all ORM relationships
configure_mappers()

print("Relationships configured successfully!")

print("\nRegistered tables:")

for table in Base.metadata.sorted_tables:
    print(table.name)

print("\nTotal tables:", len(Base.metadata.tables))