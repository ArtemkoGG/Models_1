from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, Column, DateTime, Enum as SQLEnum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from settings import Base


class RequestStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"


class RepairRequest(Base):
    __tablename__ = "repair_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    photo_url: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[RequestStatus] = mapped_column(SQLEnum(RequestStatus), default=RequestStatus.new, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())


    user: Mapped["User"] = relationship(back_populates="repair_requests", foreign_keys=[user_id])
    admin: Mapped["User"] = relationship(back_populates="assigned_repair_requests", foreign_keys=[admin_id])
    admin_messages: Mapped[list["AdminMessage"]] = relationship(back_populates="repair_request")
    service_records: Mapped["ServiceRecord"] = relationship(back_populates="repair_request")

    def __str__(self):
        return f"<RepairRequest {self.id} - {self.status}>"



class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(100), nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    repair_requests: Mapped[list["RepairRequest"]] = relationship(
        back_populates="user",
        foreign_keys="[RepairRequest.user_id]"
    )
    assigned_repair_requests: Mapped[list["RepairRequest"]] = relationship(
        back_populates="admin",
        foreign_keys="[RepairRequest.admin_id]"
    )

    admin_messages: Mapped[list["AdminMessage"]] = relationship(back_populates="admin")

    def __str__(self):
        if self.is_admin:
            return f"<Admin> з {self.id} та {self.username}"
        return f"<User> з {self.id} та {self.username}. "


class AdminMessage(Base):
    __tablename__ = "admin_messages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    request_id: Mapped[int] = mapped_column(ForeignKey("repair_requests.id"), nullable=False)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.id"))


    repair_request: Mapped["RepairRequest"] = relationship("RepairRequest", back_populates="admin_messages")
    admin: Mapped["User"] = relationship("User", back_populates="admin_messages")


class ServiceRecord(Base):
    __tablename__ = "service_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    pay: Mapped[str] = mapped_column(String(50), nullable=False)
    parts_used: Mapped[str] = mapped_column(Text, nullable=True)
    warranty_info: Mapped[str] = mapped_column(Text, nullable=False)
    data_completed: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    request_id: Mapped[int] = mapped_column(ForeignKey("repair_requests.id"), nullable=False)
    repair_request: Mapped["RepairRequest"] = relationship("RepairRequest", back_populates="service_records")

    def __str__(self):
        return f"<ServiceRecord> з {self.id} та {self.pay}"