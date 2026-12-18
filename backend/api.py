import boto3
from moto import mock_aws
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List
import draw

# Start a local mock AWS environment (no Docker or card needed)
mock = mock_aws()
mock.start()

app = FastAPI(title="Secret Santa, Sorted API (DynamoDB)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Real boto3 DynamoDB resource
dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
TABLE_NAME = "SecretSantaGroups"

table = dynamodb.create_table(
    TableName=TABLE_NAME,
    KeySchema=[{"AttributeName": "group_id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "group_id", "AttributeType": "S"}],
    BillingMode="PAY_PER_REQUEST",
)


class DrawRequest(BaseModel):
    group_id: str = "default"
    participants: List[str]
    exclusions: Dict[str, List[str]] = {}


class DropoutRequest(BaseModel):
    group_id: str = "default"
    dropped_user: str


@app.post("/draw")
def create_draw(req: DrawRequest):
    try:
        assignment = draw.generate_draw(req.participants, req.exclusions)
        table.put_item(
            Item={
                "group_id": req.group_id,
                "assignment": assignment,
                "exclusions": req.exclusions,
                "participants": req.participants,
            }
        )
        return {"status": "drawn", "count": len(assignment)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/match/{group_id}/{user}")
def get_my_match(group_id: str, user: str):
    """Returns ONLY this user's assigned receiver (zero-leak design)."""
    res = table.get_item(Key={"group_id": group_id})
    group = res.get("Item")
    if not group:
        raise HTTPException(status_code=404, detail="Group not found.")
    receiver = group["assignment"].get(user)
    if not receiver:
        raise HTTPException(status_code=404, detail="Participant not found or dropped out.")
    return {"giver": user, "receiver": receiver}


@app.post("/dropout")
def dropout(req: DropoutRequest):
    res = table.get_item(Key={"group_id": req.group_id})
    group = res.get("Item")
    if not group:
        raise HTTPException(status_code=404, detail="Group not found.")
    try:
        updated = draw.handle_dropout(
            group["assignment"], req.dropped_user, group["exclusions"]
        )
        group["assignment"] = updated
        table.put_item(Item=group)
        return {
            "status": "patched",
            "dropped_user": req.dropped_user,
            "remaining": len(updated),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))