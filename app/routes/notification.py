from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from app.database.oauth import get_current_user
from ..models import User
from app.schemas import NotificationCreate, NotificationUpdate
from app.utils.functions import (gettingNoti, addingNoti, updatingNoti, updateNotiRead)

router = APIRouter(prefix="/notification", tags=["Notification"])

# ============================================================
# GETTING NOTIFICATION
# ============================================================
@router.get('/')
def get_notification(current_user: User = Depends(get_current_user)):
    try:
        if current_user.id:
            response = gettingNoti(current_user.id)
            return {
                "notifications": response
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Unable to fetch notifications"
            )
    except Exception as e:
        print(f"Error fetching notification: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================
# ADDING NOTIFICATION
# ============================================================
@router.post('/')
def add_notification(data: NotificationCreate, current_user: User = Depends(get_current_user)):
    try:
        # debug this function
        refined_data = {}

        if data.user_id:
            refined_data["user_id"] = data.user_id
        else:
            refined_data["user_id"] = current_user.id

        refined_data["message"] = data.message
        refined_data["read"] = data.read
        refined_data["action"] = data.action
        refined_data["mode"] = data.mode
        refined_data["link"] = data.link

        response = addingNoti(refined_data)
        return response
            
    except HTTPException:
        raise
    
    except Exception as e:
        print(f"Error fetching notification: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ============================================================
# UPDATING NOTIFICATION
# ============================================================
@router.put('/')
def update_notification(data: NotificationUpdate, current_user: User = Depends(get_current_user)):
    try:
        if current_user.id:
            response = updatingNoti(data, current_user.id)
            return response
        else:
           raise HTTPException(
                status_code=500,
                detail="Unable to update notification"
            ) 
    except Exception as e:
        print(f"Error fetching notification: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.put('/read')
def update_notification(current_user: User = Depends(get_current_user)):
    try:
        if current_user.id:
            updateNotiRead()
            return {"message": "Notification read"}
        else:
           raise HTTPException(
                status_code=500,
                detail="Unable to update notification"
            ) 
    except Exception as e:
        print(f"Error fetching notification: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

