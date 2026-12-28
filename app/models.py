from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, Date, Numeric, Boolean,
    TIMESTAMP, CheckConstraint, DateTime, Float, ARRAY, JSON, Table
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database.db import Base ## check for proper base
from typing import Set
from sqlalchemy.dialects.postgresql import JSONB

# id is subject to change from integer to string

party_members = Table(
    "party_members",
    Base.metadata,
    Column("party_id", ForeignKey("party.id"), primary_key=True),
    Column("user_id", ForeignKey("users.id"), primary_key=True),
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    # Supabase Auth user ID
    supabase_user_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    full_name = Column(String, nullable=False)

    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )
    role = Column(String, nullable=False)
    account_number = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Adventurers(Base):
    __tablename__ = "adventurers"

    id = Column(Integer, primary_key=True, index=True)

    # Supabase Auth user ID
    supabase_user_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    full_name = Column(String, nullable=False)

    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )
    rank = Column(String, nullable=False)
    job_class = Column(String, nullable=False)
    skills = Column(ARRAY(String), nullable=False, default=list)
    parties = relationship(
        "Party",
        secondary=party_members,
        back_populates="members"
    )
    wallet = Column(Integer, nullable=True)
    xp = Column(Integer, default=0)
    account_number = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Party(Base):
    __tablename__ = "party"

    id = Column(Integer, primary_key=True, index=True)
    party_name = Column(String, nullable=False)
    members = relationship(
        "Adventurers",
        secondary=party_members,
        back_populates="parties"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Quest(Base):
    __tablename__ = "quest"

    id = Column(Integer, primary_key=True, index=True)
    quest_name = Column(String, nullable=False)
    quest_category = Column(String, nullable=False)
    quest_rank = Column(String, nullable=False)
    quest_description = Column(String, nullable=False)
    quest_skill = Column(ARRAY(String), nullable=False, default=list)
    quest_complexity = Column(String, nullable=False)

    quest_milestone = Column(JSONB, nullable=False)
    quest_deliverables = Column(JSONB, nullable=False)

    profile_id = Column(String, nullable=False)
    profile_name = Column(String, nullable=False)

    status = Column(String, nullable=False)
    quest_reward = Column(Integer, nullable=False)
    deadline = Column(DateTime(timezone=True), nullable=False)

class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    quest_id = Column(String, ForeignKey("quest.id"), nullable=False)
    adventurer_id = Column(String, ForeignKey("adventurers.id"), nullable=False)
    status = Column(String, nullable=False)
    reward = Column(Integer, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        String,
        nullable=False
    )

    reference_id = Column(
        String,
        nullable=False,
        unique=True
    )

    status = Column(
        String,
        nullable=False
    )

    note = Column(
        Text,
        nullable=True
    )

    type = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Notification(Base):
    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    read = Column(Boolean, default=False)
    action = Column(String, nullable=False)
    mode = Column(String, nullable=False)
    link = Column(String, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )



class PasswordResetOTP(Base):
    __tablename__ = "password_reset_otps"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    otp = Column(String)
    expires_at = Column(DateTime, nullable=False)
    
class VerifyOTP(Base):
    __tablename__ = "verify_otps"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    otp = Column(String)
    expires_at = Column(DateTime, nullable=False)