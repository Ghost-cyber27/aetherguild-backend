import uuid
import os
from datetime import datetime, timezone
import logging
import traceback
from typing import Optional
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile, 
    File, 
    Form
)
from app.database.oauth import get_current_user
from ..models import User
from app.schemas import ContractBase, ContractBaseCreate, ContractCompleted
from app.utils.functions import (addContract, getContract, updateContract, getting_quest, completed_contract_link, completed_contract_file)
from app.database.db import supabase
from operator import itemgetter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/contracts", tags=["Contracts"])

# ============================================================
# GETTING CONTRACTS
# ============================================================
@router.get('/')
def get_contract(current_user: User = Depends(get_current_user)):
    try:
        now = datetime.now(timezone.utc)

        result = getContract(current_user.id)
        contracts = result.data

        for contract in contracts:
            quest_id = contract.get("quest_id")
            id = contract.get("id")

            response = getting_quest(quest_id)
            quests = response.data

            if quests:
                quest = quests[0]

                deadline = quest.get("deadline")
                status = quest.get("status")
                profile_id = quest.get("profile_id")

                if deadline and status not in ["completed", "failed"]:
                    deadline_date = datetime.fromisoformat(
                        deadline.replace("Z", "+00:00")
                    )

                    if deadline_date < now:
                        supabase.table("quest").update({
                            "status": "failed"
                        }).eq("id", quest["id"]).execute()

                        # Update the contract
                        updateContract(id)

                        # Add notification
                        supabase.table("notification").insert({
                            "user_id": profile_id,
                            "message": "The adventurer assigned to your have failed",
                            "read": False,
                            "action": "write",
                            "mode": "repost"
                        }).execute()

                        quest["status"] = "failed"

                # Attach quest to its contract
                contract["quest"] = quest
            else:
                contract["quest"] = None

        return {
            "contracts": contracts
        }

    except Exception as e:
        logger.exception("Error getting contract")

        raise HTTPException(
            status_code=500,
            detail="Failed to get contract. Check backend logs."
        )

@router.get('/adventurer/{id}')
def get_contract_adventurer(id: str, current_user: User = Depends(get_current_user)):
    try:
        if current_user:
            result = getContract(id)
            return {
                "data": result
            }
    except Exception as e:
        logger.exception("Error getting contract")
        
        raise HTTPException(
            status_code=500,
            detail="Failed to get contract. Check backend logs."
        )
# ============================================================
# ADDING CONTRACTS
# ============================================================
@router.post('/')
def add_contract(data: ContractBaseCreate, current_user: User = Depends(get_current_user)):
    try:
        refined_data = {
            "quest_id": data.quest_id,
            "adventurer_id": current_user.id,
            "status": data.status,
            "reward": data.reward
        }

        addContract(refined_data)

        return {"message": "Successfully added contract"}
    except Exception as e:
        logger.exception("Error adding contract")
        print("Exception type:", type(e).__name__)
        print("Exception details:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Failed to add contract. Check backend logs."
        )

# ============================================================
# UPDATING CONTRACTS
# ============================================================
@router.put('/')
def update_contract():
    pass


# ============================================================
# FINISHED CONTRACTS
# ============================================================
@router.post('/complete')
async def finised_contract(
    id: int = Form(...),
    user_id: str = Form(...),
    message: str = Form(...),
    read: bool = Form(False),
    action: str = Form(...),
    mode: str = Form(...),
    link: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user)):
    # for both links and file(supabase storage) and update with notification
    try:
        file_path = None

        if file:
            refined_data = {
                "user_id": user_id,
                "message": message,
                "read": read,
                "action": action,
                "mode": mode,
            }
            extension = os.path.splitext(file.filename)
            file_name = f"{uuid.uuid4()}{extension}"

            file_path = f"{current_user.id}/{file_name}"

            file_content_type = file.content_type

            file_content = await file.read()

            result = completed_contract_file(
                file_path=file_path, 
                content_type=file_content_type, 
                file_content= file_content,
                data=refined_data
            )
            
            # payment function

            return {
                "success": True,
                "message": "Contract completed successfully",
                "result": result
            }
        else:
            refined_data = {
                "user_id": user_id,
                "message": message,
                "read": read,
                "action": action,
                "mode": mode,
                "link": link
            }

            result = completed_contract_link(id, refined_data)

            # payment function

            return {
                "success": True,
                "message": "Contract completed successfully",
                "result": result
            }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Error updating contract status")
        print("Exception type:", type(e).__name__)
        print("Exception details:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Failed to update contract status. Check backend logs."
        )