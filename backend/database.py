import os
from sqlalchemy import create_engine, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

class Base(DeclarativeBase):
    pass

class TicketRow(Base):
    __tablename__ = "tickets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(20))

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///./support.db"), pool_pre_ping=True)
Session = sessionmaker(bind=engine, expire_on_commit=False)

def get_db():
    with Session() as session:
        yield session
