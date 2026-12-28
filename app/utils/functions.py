from ..schemas import RegisterRequest
from ..database.db import supabase
from fastapi.encoders import jsonable_encoder
from dotenv import load_dotenv
import os
import httpx
import uuid

load_dotenv()

SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")

def add_client(data, id):
    print(data)
    refined_data = {"supabase_user_id": id, "email": data["email"], "full_name": data["full_name"], "account_number": data['account_number'], "bank_name": data["bank_name"]}
    result = supabase.table("client").insert(refined_data).execute()
    print(result)

def add_adventurer(data, id):
    print(data)
    refined_data = {
        "supabase_user_id": id,
        "full_name": data["full_name"],
        "email": data["email"],
        "job_class": data["job_class"],
        "rank": data["rank"],
        "skills": data["skills"],
        "parties": data["parties"],
        "wallet": data["wallet"],
        "xp": data["xp"],
        "account_number": data['account_number'], 
        "bank_name": data["bank_name"]
    }
    result = supabase.table("adventurers").insert(refined_data).execute()
    print(result)

def update_ranking(rank: str, id:str):
    check = (
        supabase
        .table("adventurers")
        .select("*")
        .eq("supabase_user_id", id)
        .execute()
    )

    print("Found:", check.data)

    result = (
        supabase
        .table("adventurers")
        .update({"rank": rank})
        .eq("supabase_user_id", id)
        .select("*")
        .execute()
    )
    print("ID:", repr(id))
    print("FOUND:", check.data)

    print("Update:", result.data)

    return result

def get_user(id: str, role: str):
    if role == "client":
        result = supabase.table('client').select('*').eq('supabase_user_id', id).execute()
        return result
    else:
        result = supabase.table('adventurers').select('*').eq('supabase_user_id', id).execute()
        return result

def rankingAdventurers():
    result = supabase.table("adventurers").select('*').order("xp", desc=True).execute()
    return result

def update_userInfo(user, data):
    if user["role"] == "adventurer":
        result = supabase.table("adventurers").update({
            "full_name": data["full_name"],
            "email": data["email"],
            "skills": data["skills"]
        }).eq("supabase_user_id", user["id"]).execute()
        print(result)
    else:
        result = supabase.table("clients").update({
            "email": data["email"],
            "full_name": data["full_name"]
        }).eq("supabase_user_id", user["id"]).execute()
        print(result)

def adding_questData(data):
    data = jsonable_encoder(data)
    result = supabase.table("quest").insert(data).execute()
    print(result)

def getting_quest(id):
    result = supabase.table("quest").select("*").eq("id", id).execute()
    return result

def update_quest(data, id):
    result = supabase.table("quest").update({"status": "accepted"}).eq("id", id).execute()
    print(result)

    if result.data:
        contract = supabase.table("contracts").insert(data).execute()
        print(f"contract created: {contract}")
        return contract
    
def complete_quest(id: int):
    result = supabase.table("quest").update({"status": "completed"}).eq("id", id).execute()
    print(result)
    return result

def repost_quest(id: int, date):
    result = supabase.table("quest").update({"deadline": date}).eq("id", id).execute()
    print(result)
    return result

def delete_quest_from_db(id):
    result = supabase.table("quest").delete().eq("id", id).execute()
    print(result)
    return result

def gettingNoti(id):
    result = supabase.table("notification").select("*").eq("user_id", id).execute()
    print(result)
    return result

def addingNoti(data):
    result= supabase.table("notification").insert(data).execute()
    print(result)
    return result

def updatingNoti(data, id):
    if data.message:
        result = supabase.table("notification").update({"message": data.message}).eq("user_id", id).execute()
        print(result)
        return result
    elif data.read:
        result = supabase.table("notification").update({"read": data.read}).eq("user_id", id).execute()
        print(result)
        return result

def updateNotiRead():
    result = supabase.table("notification").update({"read": True}).execute()
    print(result)
    return result

def add_payment(data):
    result = supabase.table("payments").insert(data).execute()
    return result

def addContract(data):
    result = supabase.table('contracts').insert(data).execute()
    return result

def getContract(id: str):
    result = supabase.table('contracts').select('*').eq("adventurer_id", id).execute()
    return result

def updateContract(id: int):
    result = supabase.table("contracts").update({
        "status": "failed"
    }).eq("id", id).execute()
    print(result)
    return result

def completed_contract_link(id: int, data):
    contract = supabase.table("contracts").update({"status": "complete"}).eq("id", id)
    print(contract)

    result = supabase.table("notification").insert(data).execute()
    
    print(result)
    return result


def completed_contract_file(file_path, file_content, content_type, data):
    contract = supabase.table("contracts").update({"status": "complete"}).eq("id", id).execute()

    print(contract)

    supabase.storage.from_("contracts").upload(
        path=file_path,
        file=file_content,
        file_options={
            "content-type": content_type or "application/octet-stream",
            "upsert": "false"
        }
    )

    # Generate temporary URL
    response = supabase.storage.from_("contracts").create_signed_url(
        file_path,
        3600
    )

    file_url = response.get("signedURL")

    result = supabase.table("notification").insert({
        "user_id": data.user_id,
        "message": data.message,
        "read": data.read,
        "action": data.action,
        "mode": data.mode,
        "link": file_url
    }).execute()
    print(result)
    return result

async def creating_recipient(
        name: str,
        account_number: str,
        bank_code: str
):
    url = "https://api.paystack.co/transferrecipient"
    
    payload = {
        "type": "nuban",
        "name": name,
        "account_number": account_number,
        "bank_code": bank_code,
        "currency": "NGN"
    }

    headers = {
        "Authorization": f"Bearer {SECRET_KEY}",
        "Content-Type": "application/json"
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(
                url,
                json=payload,
                headers=headers
            )

            response.raise_for_status()

            result = response.json()

            if result.get("status"):
                print("Recipient created successfully!")
                
                return result["data"]
            else:
                print("Paystack error:", result.get("message"))
    
    except httpx.HTTPStatusError as e:
        print("HTTP Error:", e.response.status_code)
        print(e.response.text)

    except httpx.RequestError as e:
        print("Connection Error:", e)

    except ValueError:
        print("Could not decode Paystack's response.")

async def transfer_money(
        recipient_code: str,
        amount: float,
        reason: str
):
    url = "https://api.paystack.co/transfer"

    # Convert Naira to Kobo
    amount_in_kobo = int(amount * 100)

    payload = {
        "source": "balance",
        "amount": amount_in_kobo,
        "recipient": recipient_code,
        "reason": reason,
        "currency": "NGN",
        "reference": f"div1_{uuid.uuid4().hex[:24]}"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            url,
            json=payload,
            headers={
                "Authorization": f"Bearer {SECRET_KEY}",
                "Content-Type": "application/json"
            }
        )

    return response.json()
