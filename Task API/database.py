from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]

# Format: mysql+pymysql://<username>:<password>@<host>:<port>/<database_name>
# Agar password mein '@' ya special chars hain toh urllib.parse.quote_plus use kar lena
#env_databse

engine = create_engine(
    DATABASE_URL,
    echo=False  ,          # SQL queries console mein dekhne ke liye (prod mein False kar dena)
    pool_pre_ping=True, # Stale / disconnected MySQL connections ko auto-check aur reconnect karta hai
    pool_size=10,       # Active connection pool size
    max_overflow=20,    # Peak load par extra temporary connections
    pool_recycle=1800,  # Har 30 min (1800s) mein connection refresh (MySQL wait_timeout issues se bachne ke liye)
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


from datetime import date
from sqlalchemy import Date, Integer, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(225), nullable=False)
    # password: Mapped[str | None] = mapped_column(String(20), nullable=True) # only fot reference remoe it for real uses

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer,ForeignKey('users.id'), nullable=False)
    title: Mapped[str ] = mapped_column(String(60), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)


Base.metadata.create_all(bind=engine)


# FastAPI / service layer ke liye session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()