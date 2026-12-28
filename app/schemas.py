from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ============================================================
# USER
# ============================================================

class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    role: str


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    skills: Optional[List[str]] = None
    xp: Optional[int] = None
    account_number: Optional[str] = None
    bank_name: Optional[str] = None

class BankInfoUpdate(BaseModel):
    account_number: Optional[str] = None
    bank_name: Optional[str] = None

class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    role: str
    password: str
    skills: Optional[List[str]] = None
    rank: Optional[str] = None
    job_class: Optional[str] = None
    parties: Optional[str] = None
    wallet: Optional[int] = None
    xp: Optional[int] = None
    account_number: Optional[str] = None
    bank_name: Optional[str] = None

class Trial(BaseModel):
    full_name: str
    email: EmailStr
    role: str
    password: str
    skills: Optional[List[str]] = None
    rank: Optional[str] = None
    job_class: Optional[str] = None
    parties: Optional[str] = None
    wallet: Optional[int] = None
    redirectUrl: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class GoogleLoginResponse(BaseModel):
    url: str


class UserResponse(UserBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# ADVENTURER
# ============================================================

class AdventurerBase(BaseModel):
    full_name: str
    email: EmailStr
    rank: str
    job_class: str
    skills: List[str] = Field(default_factory=list)
    wallet: Optional[int] = None
    xp: int


class AdventurerCreate(AdventurerBase):
    pass


class AdventurerUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    rank: Optional[str] = None
    job_class: Optional[str] = None
    skills: Optional[List[str]] = None
    wallet: Optional[int] = None
    xp: Optional[int] = None


class AdventurerResponse(AdventurerBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# PARTY
# ============================================================

class PartyBase(BaseModel):
    party_name: str


class PartyCreate(PartyBase):
    member_ids: List[int] = Field(default_factory=list)


class PartyUpdate(BaseModel):
    party_name: Optional[str] = None
    member_ids: Optional[List[int]] = None


class PartyResponse(PartyBase):
    id: int
    created_at: Optional[datetime] = None
    members: List[UserResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# QUEST
# ============================================================
class QuestMilestone(BaseModel):
    name: str
    description: str
    deliverables: List[str] = Field(default_factory=list)

class QuestBase(BaseModel):
    quest_name: str
    quest_category: str
    quest_rank: str
    quest_description: str
    quest_skill: List[str] = Field(default_factory=list)
    quest_complexity: str
    quest_milestone: List[QuestMilestone] = Field(default_factory=list)
    quest_deliverables: List[str] = Field(default_factory=list)
    quest_reward: int
    profile_name: str
    profile_id: str
    status: str
    deadline: datetime

class QuestCrewCreate(BaseModel):
    description: str


class QuestCreate(QuestBase):
    quest_name: str
    quest_category: str
    quest_rank: str
    quest_description: str
    quest_skill: List[str] = Field(default_factory=list)
    quest_complexity: str
    quest_milestone: List[QuestMilestone] = Field(default_factory=list)
    quest_deliverables: List[str] = Field(default_factory=list)
    quest_reward: int
    status: str
    deadline: datetime


class QuestUpdate(BaseModel):
    quest_name: Optional[str] = None
    quest_category: Optional[str] = None
    quest_rank: Optional[str] = None
    quest_description: Optional[str] = None
    quest_skill: Optional[List[str]] = None
    quest_complexity: Optional[str] = None
    quest_milestone: Optional[str] = None
    quest_deliverables: Optional[str] = None
    status: Optional[str] = None
    quest_reward: Optional[int] = None


class QuestResponse(QuestBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# CONTRACT
# ============================================================
class ContractBase(BaseModel):
    id: int
    quest_id: int
    adventurer_id: str
    status: str
    reward: int

class ContractBaseCreate(BaseModel):
    quest_id: int
    status: str
    reward: int

class ContractCompleted(BaseModel):
    id: int
    user_id: str
    message: str
    read: bool
    action: str
    mode: str
    link: Optional[str] = None
    file: Optional[str] = None


class ContractResponse(ContractBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

# ============================================================
# PAYMENT
# ============================================================

class PaymentBase(BaseModel):
    user_id: str
    reference_id: str
    status: str
    type: str
    note: Optional[str] = None


class PaymentCreate(BaseModel):
    email: EmailStr
    amount: int


class PaymentUpdate(BaseModel):
    status: Optional[str] = None
    note: Optional[str] = None

class PaymentEscrow(BaseModel):
    amount: float


class PaymentResponse(PaymentBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# NOTIFICATION
# ============================================================
class NotificationBase(BaseModel):
    user_id: str
    title: str
    message: str
    read: bool
    action: str
    mode: str
    link: Optional[str] = None

class NotificationCreate(BaseModel):
    user_id: Optional[str] = None
    message: str
    read: bool
    action: str
    mode: str
    link: Optional[str] = None

class NotificationUpdate(BaseModel):
    message: Optional[str] = None
    read: Optional[bool] = False
    action: Optional[str] = None
    mode: Optional[str] = None
    link: Optional[str] = None


# ============================================================
# PASSWORD RESET OTP
# ============================================================

class PasswordResetOTPCreate(BaseModel):
    email: EmailStr
    otp: str
    expires_at: datetime


class PasswordResetOTPResponse(BaseModel):
    id: int
    email: EmailStr
    expires_at: datetime

    # Don't return the OTP to the client
    model_config = ConfigDict(from_attributes=True)


# ============================================================
# VERIFY OTP
# ============================================================

class VerifyOTPCreate(BaseModel):
    email: EmailStr
    otp: str
    expires_at: datetime


class VerifyOTPResponse(BaseModel):
    id: int
    email: EmailStr
    expires_at: datetime

    # Don't return the OTP to the client
    model_config = ConfigDict(from_attributes=True)
