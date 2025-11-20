from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, Numeric, CheckConstraint, Boolean, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, declared_attr
from .database import Base
from . import enums as e

class BaseMixin:
    __abstract__ = True

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    @declared_attr
    def __tablename__(cls):
        # автоматически делает имя таблицы в нижнем регистре + во множественном числе
        return cls.__name__.lower() + "s"
    
class User(BaseMixin, Base):
    email           = Column(String, unique=True)
    hashed_password = Column(String, nullable=False)
    name            = Column(String)

class Organization(BaseMixin, Base):
    name       = Column(String, nullable=False)

class OrganizationMember(BaseMixin, Base):
    __tablename__ = "organization_members"

    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id         = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role            = Column(Integer, nullable=False) # RoleEnum здесь и в похожих местах не используем Enum из алхимии т.к. в базе будут VARCHAR (или TEXT), а мы хотим инты

    __table_args__ = (
        UniqueConstraint('organization_id', 'user_id', name='uq_organization_user'), # уникальная пара organization_id + user_id
        e.enum_check_constraint(e.RoleEnum, "role"), # констрейнт по энамам
    )

    # Опционально: связи для удобного ORM
    organization = relationship("Organization", back_populates="members")
    user = relationship("User", back_populates="organizations")


# Чтобы связи работали с User и Organization, добавляем обратные связи
Organization.members = relationship("OrganizationMember", back_populates="organization", cascade="all, delete-orphan")
User.organizations = relationship("OrganizationMember", back_populates="user", cascade="all, delete-orphan")

class Contact(BaseMixin, Base):
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    owner_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name            = Column(String)
    email           = Column(String)
    phone           = Column(String)

    organization = relationship("Organization", back_populates="contacts")
    owner = relationship("User", back_populates="contacts")

Organization.contacts = relationship("Contact", back_populates="organization", cascade="all, delete-orphan")
User.contacts = relationship("Contact", back_populates="owner", cascade="all, delete-orphan")

class Deal(BaseMixin, Base):
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    contact_id = Column(Integer, ForeignKey("contacts.id", ondelete="RESTRICT"))  # нельзя удалить контакт с сделками
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    title = Column(String, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), nullable=False)
    status = Column(Integer, nullable=False)  # DealStatus
    stage = Column(Integer, nullable=False)   # DealStage

    __table_args__ = (
        CheckConstraint(f"(status != '{e.DealStatus.won.value}') OR (amount > 0)", name="chk_won_positive_amount"),
        e.enum_check_constraint(e.DealStatus, "status"), # констрейнт по энамам
        e.enum_check_constraint(e.DealStage, "stage"), # констрейнт по энамам
    )

    # ORM связи
    organization = relationship("Organization", back_populates="deals")
    contact = relationship("Contact", back_populates="deals")
    owner = relationship("User", back_populates="deals")
    tasks = relationship("Task", back_populates="deal", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="deal", cascade="all, delete-orphan")

Organization.deals = relationship("Deal", back_populates="organization", cascade="all, delete-orphan")
Contact.deals = relationship("Deal", back_populates="contact", cascade="all, delete-orphan")
User.deals = relationship("Deal", back_populates="owner", cascade="all, delete-orphan")

class Task(BaseMixin, Base):
    deal_id = Column(Integer, ForeignKey("deals.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    is_done = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        CheckConstraint("due_date IS NULL OR due_date >= CURRENT_DATE", name="chk_due_date_not_past"),
    )

    deal = relationship("Deal", back_populates="tasks")

class Activity(BaseMixin, Base):
    deal_id = Column(Integer, ForeignKey("deals.id", ondelete="CASCADE"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    type = Column(Integer, nullable=False)  # ActivityType
    payload = Column(JSON, nullable=True)

    deal = relationship("Deal", back_populates="activities")
    author = relationship("User", back_populates="activities")

    __table_args__ = (
        e.enum_check_constraint(e.ActivityType, "type"), # констрейнт по энамам
    )

User.activities = relationship("Activity", back_populates="author", cascade="all, delete-orphan")