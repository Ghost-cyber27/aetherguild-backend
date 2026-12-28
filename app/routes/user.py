from fastapi import (APIRouter, Depends, HTTPException)
from app.database.oauth import get_current_user
from app.models import User

from app.utils.functions import get_user, rankingAdventurers

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def get_my_profile(user = Depends(get_current_user)):
    return {"message": "Success", "user_id": user}


@router.get("/adventurer")
def get_adventurers(current_user: User = Depends(get_current_user)):
    try:
        result = get_user(current_user.id, 'adventurer')

        if result is None:
            raise HTTPException(
                status_code=400, 
                detail='No result returned'
            )

        return {"data": result.data}
    except Exception as e:
        print(f"Error fetching adventurers: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/ranking")
def ranking(current_user: User = Depends(get_current_user)):
    try:
        result = rankingAdventurers()

        return {"data": result}
    except Exception as e:
        print(f"Error fetching ranking: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.put("/xp")
def update_xp(current_user: User = Depends(get_current_user)):
    pass