from datetime import datetime, timezone, timedelta
import logging
import traceback
import re
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from app.database.oauth import get_current_user
from ..models import User
from ..schemas import (QuestCrewCreate, QuestCreate, ContractBaseCreate)
from app.database.db import supabase
from app.crew import create_guild_crew
from dotenv import load_dotenv
from app.utils.functions import (adding_questData, update_quest, delete_quest_from_db, complete_quest, repost_quest)
import json

load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/quests", tags=["Quests"])

# ============================================================
# GETTING QUESTS
# ============================================================
@router.get('/')
def getting_quests(current_user: User = Depends(get_current_user)):
    try:
        response = (
            supabase
            .table("quest")
            .select("*")
            .eq("status", "open")
            .execute()
        )

        quests = response.data

        now = datetime.now(timezone.utc)

        for quest in quests:
            deadline = quest.get("deadline")
            status = quest.get("status")

            if deadline and status not in ["completed", "failed"]:
                deadline_date = datetime.fromisoformat(
                    deadline.replace("Z", "+00:00")
                )

                if deadline_date < now:
                    # Update quest status in Supabase
                    supabase.table("quest").update({
                        "status": "failed"
                    }).eq("id", quest["id"]).execute()

                    # Add notification
                    supabase.table("notification").insert({
                        "user_id": current_user.id,
                        "message": "Your quest deadline has elasped",
                        "read": False,
                        "action": "write",
                        "mode": "repost"
                    }).execute()

                    # Update the returned quest immediately
                    quest["status"] = "failed"

        return {
            "success": True,
            "quests": quests
        }

    except Exception as e:
        print(f"Error fetching quests: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/me")
def getting_my_quests(current_user: User = Depends(get_current_user)):
    try:
        response = (
            supabase
            .table("quest")
            .select("*")
            .eq("profile_id", current_user.id)
            .execute()
        )

        quests = response.data

        now = datetime.now(timezone.utc)

        for quest in quests:
            deadline = quest.get("deadline")
            status = quest.get("status")

            if deadline and status not in ["completed", "failed"]:
                deadline_date = datetime.fromisoformat(
                    deadline.replace("Z", "+00:00")
                )

                if deadline_date < now:
                    # Update quest status in Supabase
                    supabase.table("quest").update({
                        "status": "failed"
                    }).eq("id", quest["id"]).execute()

                    # Update the returned quest immediately
                    quest["status"] = "failed"

        return {
            "success": True,
            "quests": quests
        }

    except Exception as e:
        print(f"Error fetching quests: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================
# CREATING QUESTS
# ============================================================
@router.post('/create')
def creating_quests(data: QuestCrewCreate, current_user: User = Depends(get_current_user)):
    try:
        crew = create_guild_crew(
            client_request=data.description,
        )
        result = crew.kickoff()

        # Debug CrewAI output
        print("CREW RAW OUTPUT:", result)
        print("CREW PYDANTIC OUTPUT:", result.pydantic)

        quest = result.pydantic

        # Fallback if Pydantic output is unavailable
        if quest is not None:
            quest_data = quest.model_dump()
        else:
            raw_output = getattr(result, "raw", None)

            if not raw_output:
                raise ValueError(
                    "CrewAI completed but returned no structured or raw output."
                )

            try:
                cleaned_output = raw_output.strip()

                cleaned_output = re.sub(
                    r"^```(?:json)?\s*",
                    "",
                    cleaned_output,
                    flags=re.IGNORECASE
                )

                cleaned_output = re.sub(
                    r"\s*```$",
                    "",
                    cleaned_output
                )
                quest_data = json.loads(raw_output)
            except json.JSONDecodeError:
                raise ValueError(
                    f"CrewAI returned invalid JSON: {raw_output}"
                )

        print("FINAL QUEST DATA:", quest_data)

        return {
            "success": True,
            "proposal": quest_data
        }
    except Exception as e:
        print(f"Error adding quests: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


    
# ============================================================
# ADDING QUESTS
# ============================================================
@router.post('/', status_code=status.HTTP_201_CREATED)
def adding_quests(data: QuestCreate, current_user: User = Depends(get_current_user)):
    try:
        refined_data = {
            "profile_id": current_user.id,
            "profile_name": data.profile_name,
            "quest_name": data.quest_name,
            "quest_category": data.quest_category,
            "quest_rank": data.quest_rank,
            "quest_description": data.quest_description,
            "quest_skill": data.quest_skill,
            "quest_complexity": data.quest_complexity,
            "quest_reward": data.quest_reward,
            "quest_milestone": data.quest_milestone,
            "quest_deliverables": data.quest_deliverables,
            "status": data.status,
            "deadline": data.deadline,
        }
        if data.profile_id == current_user.id:
            adding_questData(refined_data)

            return {
                "message": "Successfully added quest"
            }
    except Exception as e:
        logger.exception("Error adding quest")
        print("Exception type:", type(e).__name__)
        print("Exception details:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Failed to add quest. Check backend logs."
        )

# ============================================================
# DELETING QUESTS
# ============================================================
@router.delete("/{id}")
def delete_quest(id: str, current_user: User = Depends(get_current_user)):
    try:
        response = delete_quest_from_db(id)

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Quest not found"
            )

        return {
            "success": True,
            "message": "Quest deleted successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        print(f"Error deleting quest: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete quest"
        )


# ============================================================
# UPDATING QUESTS
# ============================================================
@router.put('/')
def update_quest_in_db(data: ContractBaseCreate, current_user: User = Depends(get_current_user)):
    try:
        print(f"raw data: {data}")
        refined_data = {
            "quest_id": data.quest_id,
            "adventurer_id": current_user.id,
            "status": data.status,
            "reward": data.reward,
        }

        print(f"refined data: {refined_data}")

        result = update_quest(refined_data, data.quest_id)

        if result:
            return {
                "success": True,
                "message": "Successfully updated quest and created contract"
            }
    except HTTPException:
        raise

    except Exception as e:
        print(f"Error updating quest: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to update quest"
        )

@router.put('/complete/{id}')
def completedQuest(id: int, current_user: User = Depends(get_current_user)):
    try:
        result = complete_quest(id)

        if result:
            return {
                "success": True,
                "message": "Quest Successfully Completed"
            }
    except HTTPException:
        raise

    except Exception as e:
        print(f"Error updating status quest: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to update quest"
        )

# ============================================================
# REPOSTING QUESTS
# ============================================================
@router.put('/repost')
def respostQuest(id: int, current_user: User = Depends(get_current_user)):
    try:
        today = datetime.now()

        new_date = today + timedelta(days=30)

        result = repost_quest(id, new_date)

        if result:
            return {
                "success": True,
                "message": "Quest Successfully Reposted"
            }
    except HTTPException:
        raise

    except Exception as e:
        print(f"Error reposting quest: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to repost quest"
        )


