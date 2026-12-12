
from database import engine
from sqlalchemy import inspect

inspector = inspect(engine)

tables = inspector.get_table_names()

print("DATABASE TABLES:")

for table in tables:
    print("-", table)
