from datetime import datetime
from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class TimeRecord(Base):
    __tablename__="time_records"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )
    timezone: Mapped[str] = mapped_column(
        String(50)
    )
    local_time: Mapped[datetime] = mapped_column(
        DateTime
    )
    utc_time: Mapped[datetime] = mapped_column(
        DateTime   
    )
    weekday: Mapped[str] = mapped_column(
        String(20)
    )
    unix_timestamp: Mapped[int] = mapped_column(
        Integer
    )