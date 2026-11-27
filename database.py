from sqlalchemy import create_engine, String, CheckConstraint, func
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, sessionmaker
)
from datetime import datetime
from config import DATABASE_URI, ALLOWED_IMPORTANCE


engine = create_engine(DATABASE_URI)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

class Todo(Base):
    __tablename__ = "tasks"
    id:Mapped[int] = mapped_column(primary_key=True)
    content:Mapped[str] = mapped_column(String(100))
    completed:Mapped[bool] = mapped_column(default=False)
    importance:Mapped[int] = mapped_column(default=4)
    created_at:Mapped[datetime] = mapped_column(
        default=lambda: datetime.now().replace(microsecond=0),
        onupdate=lambda: datetime.now().replace(microsecond=0))

    __table_args__ = (
        CheckConstraint(
            importance.in_(ALLOWED_IMPORTANCE),
            name='check_todo_importance'
        ),
        CheckConstraint(
            func.char_length(content) <=100,
            name='ck_todo_content_max_100'
        ),
    )

def init_db():
    Base.metadata.create_all(bind=engine)