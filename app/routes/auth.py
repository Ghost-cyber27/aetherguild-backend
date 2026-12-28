from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
#from sqlalchemy.orm import Session

from ..models import User
from ..schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    Trial,
    ForgotPasswordRequest,
    GoogleLoginResponse,
    UserUpdate,
    BankInfoUpdate,
    RefreshTokenRequest
)
from ..database.db import supabase
from supabase_auth.errors import AuthApiError
from ..database.oauth import get_current_user
from ..utils.functions import add_adventurer, add_client, update_ranking, update_userInfo


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

security = HTTPBearer()


# ============================================================
# REGISTER
# ============================================================
@router.post(
    "/register/user",
    status_code=status.HTTP_201_CREATED
)
def register(user_data: RegisterRequest):
    options = {
        "data": {
            "display_name": user_data.full_name,
            "role": user_data.role,
        }
    }

    # Add adventurer-specific metadata.
    if user_data.role == "adventurer":
        options["data"].update({
            "job_class": user_data.job_class,
            "rank": user_data.rank,
            "skills": user_data.skills,
            "parties": user_data.parties,
            "wallet": user_data.wallet,
            "xp": user_data.xp,
            "account_number": user_data.account_number,
            "bank_name": user_data.bank_name
        })
        options["emailRedirectTo"] = (
            "http://localhost:5174/login"
        )

    try:
        result = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password,
            "options": options,
        })

        if not result.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration failed."
            )

        user_id = result.user.id
        access_token = (
            result.session.access_token
            if result.session is not None
            else None
        )

        # Create the profile regardless of whether email
        # confirmation is required.
        user_dict = user_data.model_dump()

        if user_data.role == "adventurer":
            add_adventurer(user_dict, user_id)
        else:
            add_client(user_dict, user_id)

        if access_token:
            return {
                "message": "Registration successful.",
                "user_id": str(user_id),
                "access_token": access_token,
                "requires_email_confirmation": False,
            }

        return {
            "message": (
                "Registration successful. "
                "Please check your email to confirm your account."
            ),
            "user_id": str(user_id),
            "access_token": None,
            "requires_email_confirmation": True,
        }

    except HTTPException:
        raise
    except Exception as e:
        # Log the exception server-side if you have a logger.
        print(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during registration: {e}"
        ) from e
    

# ============================================================
# REFRESH TOKEN
# ============================================================
@router.post("/refresh")
def refresh_token(data: RefreshTokenRequest):
    try:
        response = supabase.auth.refresh_session(data.refresh_token)

        if not response or not response.user or not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired refresh token"
            )

        return {
            "user": {
                "id": response.user.id,
                "email": response.user.email,
                "user_metadata": response.user.user_metadata
            },
            "session": {
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "token_type": response.session.token_type,
                "expires_in": response.session.expires_in
            }
        }

    except AuthApiError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    except HTTPException:
        raise

    except Exception as e:
        print("Token refresh error:", str(e))
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred."
        )


# ============================================================
# TRAIL
# ============================================================
@router.post("/trial", status_code=status.HTTP_201_CREATED)
def trials(user_data: Trial):
    try:
        result = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password,
            "options": {
                "emailRedirectTo": user_data.redirectUrl,
                "data": {
                    "display_name": user_data.full_name,
                    "role": user_data.role,
                    "job_class": user_data.job_class,
                    "rank": user_data.rank,
                    "skills": user_data.skills,
                    "parties": user_data.parties,
                    "wallet": user_data.wallet
                }
            }
        })

        # Make sure a user was actually returned
        if not result.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to register user."
            )

        # Only add adventurer when we have a session
        if result.session and result.session.access_token:
            add_adventurer(
                user_data.model_dump(),
                result.user.id
            )

        return result

    except HTTPException:
        raise

    except Exception as e:
        error_message = str(e)

        if "already registered" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already registered."
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


@router.post("/trial/update")
def update_rank(rank: str, email: str):
    result = supabase.auth.update_user({
        "data": {
            "rank": rank
        }
    })

    if not result.user:
        return "No user for the update"
    else:
        update_ranking(rank, email)
        return result


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
def login(login_data: LoginRequest):
    print(f"email: {login_data.email} and password: {login_data.password}")
    try:
        response = supabase.auth.sign_in_with_password({
            "email": login_data.email,
            "password": login_data.password
        })

        if not response or not response.user or not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid login credentials"
            )
        # determine the xp points for ranking up

        return {
            "user": {
                "id": response.user.id,
                "email": response.user.email,
                "user_metadata": response.user.user_metadata
            },
            "session": {
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "token_type": response.session.token_type,
                "expires_in": response.session.expires_in
            }
        }

    except AuthApiError as e:
        if "Email not confirmed" in str(e):
            print(f"email issue: {e}")
            raise HTTPException(
                status_code=400,
                detail="Your email address has not been confirmed."
            )
        print(f"error: {e}")
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    except HTTPException:
        raise

    except Exception as e:
        print("Login server error:", str(e))
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred."
        )


# ============================================================
# ME
# ============================================================

@router.get(
    "/me",
    # response_model=UserResponse
)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user


# ============================================================
# UPDATE ME
# ============================================================
@router.put('/me')
def update_user(payload: UserUpdate, current_user: User = Depends(get_current_user)):
    try:
        update_data = {}

        # update full name
        if payload.full_name is not None:
            update_data["data"] = {
                "display_name": payload.full_name
            }

        # update email
        if payload.email is not None:
            update_data["email"] = payload.email

        # update skill
        if payload.skills is not None:
            update_data["skills"] = payload.skills

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        result = supabase.auth.admin.update_user_by_id(
            current_user.id,
            update_data,
        )
        response = update_userInfo(current_user, payload)
        print(response)

        return {
            "message": "Profile updated successfully",
            "user": result.user
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.put('/password')
def update_password(password: str, current_user: User = Depends(get_current_user)):
    try:
        if current_user:
            supabase.auth.admin.update_user_by_id(
                current_user.id,
                {
                    "password": password
                }
            )

            return {"message": "Password updated successfully"}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to update password"
        )

@router.put('/bank')
def update_bank_info(data: BankInfoUpdate, current_user: User = Depends(get_current_user)):
    try:
        refined_data = {
            "account_number": data.account_number,
            "bank_name": data.bank_name
        }
        if current_user:
            supabase.auth.admin.update_user_by_id(
                current_user.id,
                refined_data
            )

            return {"message": "Successfully update bank information"}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to update bank info"
        )

# ============================================================
# LOGIN WITH EXTERNALS
# ============================================================
@router.post('/login/google', response_model=GoogleLoginResponse)
def login_google():
    try:
        response = supabase.auth.sign_in_with_oauth({
            "provider": "google",
            "options": {
                "redirect_to": "http://localhost:3000/auth/callback"
            },
        })

        return {"url": response.url}

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to initiate Google login.",
        )

@router.post('/login/github')
def login_github():
    try:
        response = supabase.auth.sign_in_with_oauth({
            "provider": "github",
            "options": "http://localhost:3000/auth/callback"
        })

        return {"url": response.url}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to initiate Github login.",
        )



# ============================================================
# FORGOT PASSWORD
# ============================================================
@router.post('/forgot-password')
def forgot_password(payload: ForgotPasswordRequest):
    try:
        supabase.auth.reset_password_for_email(
            payload.email,
            {
                "redirect_to": f"www.aetherguild.ng/reset-password"
            },
        )
        return{
            "message": "If an account exists with this email, a password reset link will be sent."
        }
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the password reset request.",
        )

# ============================================================
# RESET PASSWORD
# ============================================================
@router.post('/reset-password')
def reset_password(password: str):
    try:
        supabase.auth.update_user(
            {
                "password": password
            }
        )
        return {
            "message": "Password updated successfully!"
        }
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to reset password."
        )

# to get the data: user.user_metadata


# return supabase.auth.sign_up({
#     "email": data.email,
#     "password": data.password,
#     "options": {
#         "data": {
#             "display_name": data.name,
#             "role": data.role,
#             "job_class": data.job_class,
#             "rank": data.rank,
#             "skills": data.skills,
#             "country": data.country
#         }
#     }
# })
