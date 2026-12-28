from fastapi import (
    APIRouter,
    HTTPException,
    Depends
)
from app.schemas import (PaymentCreate, PaymentBase, PaymentEscrow)
from app.database.oauth import get_current_user
from ..models import User
import httpx
import os
from dotenv import load_dotenv
from app.utils.functions import (add_payment, creating_recipient, transfer_money)


router = APIRouter(prefix="/payment", tags=["Payment"])


load_dotenv()

SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")

# ============================================================
# COMPULSORY PAYMENT
# ============================================================
@router.post("/")
async def initial_payment(req: PaymentCreate):

    print(f"Email received ==> {req.email}")

    total_amount = (req.amount + 2000) * 100

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(
                "https://api.paystack.co/transaction/initialize",
                headers={
                    "Authorization": f"Bearer {SECRET_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "email": str(req.email),
                    "amount": total_amount,
                    "currency": "NGN",
                    "callback_url": "http://localhost:5173/payment",
                },
            )

            result = response.json()

            print("Paystack response:", result)

            if not response.is_success or not result.get("status"):
                raise HTTPException(
                    status_code=502,
                    detail="Could not initialize payment",
                )

            return {
                "authorizationUrl": result["data"]["authorization_url"],
                "reference": result["data"]["reference"]
            }

    except HTTPException:
        raise

    except httpx.RequestError as e:
        print(f"Paystack connection error: {e}")

        raise HTTPException(
            status_code=502,
            detail="Could not connect to Paystack",
        )

    except Exception as e:
        print(f"Payment initialization error: {e}")

        raise HTTPException(
            status_code=500,
            detail="Payment initialization failed",
        )


# ============================================================
# ESCROW PAYMENT
# ============================================================
@router.post('/escrow')
async def escrow_payment(data: PaymentEscrow, current_user: User = Depends(get_current_user)):
    try:
        print(f'name: {current_user}')
        # put the array of bank code here
        if current_user:
            full_name = current_user.user_metadata.get("display_name")
            acct = current_user.user_metadata.get("account_number")
            response = await creating_recipient(
                full_name, 
                acct, 
                "999991")

            recipient_code = response.recipient_code

            result = await transfer_money(
                recipient_code ,
                data.amount, 
                "Successfully completing your quest")

            return {
                "success": True,
                "message": "Payment was successfully made",
                "result": result
            }
    except Exception as e:
        print(f"Error with escrow payment: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ============================================================
# Verify PAYMENT
# ============================================================
@router.get('/verify')
async def verify_payment(reference: str):
    async with httpx.AsyncClient(timeout=30.0) as client:

        response = await client.get(
            f"https://api.paystack.co/transaction/verify/{reference}",
            headers={
                "Authorization": f"Bearer {SECRET_KEY}",
            },
        )

        result = response.json()

        if not response.is_success or not result.get("status"):
            raise HTTPException(
                status_code=400,
                detail="Payment verification failed",
            )

        if result["data"]["status"] != "success":
            raise HTTPException(
                status_code=400,
                detail="Payment was not successful",
            )

        return {
            "message": "Payment successful",
            "reference": result["data"]["reference"],
            "amount": result["data"]["amount"],
            "status": result["data"]["status"],
        }


# ============================================================
# SAVING PAYMENT
# ============================================================
@router.post('/save')
def save_payment(data: PaymentBase, current_user: User = Depends(get_current_user)):
    try:
        refined_data = {
            "reference_id": data.reference_id,
            "status": data.status,
            "type": data.type,
            "note": data.note,
            "user_id": data.user_id
        }

        if data.user_id == current_user.id:
            result = add_payment(refined_data)

            if result:
                return { "message": "sucessfully added"}
    except Exception as e:
        print(f"Error saving payment: {e}")
        raise HTTPException(
            status_code=500,
            detail="Payment Saving failed",
        )
