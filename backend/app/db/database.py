from sqlalchemy import create_engine , text 
from sqlalchemy.orm import sessionmaker
from backend.app.models.base import Base

DATABASE_URL = "postgresql+psycopg2://postgres:Root123@localhost:5432/stockpilot"

engine = create_engine(DATABASE_URL , echo = True )

SessionLocal = sessionmaker(
    autocommit = False ,
    autoflush = False ,
    bind = engine 
)
