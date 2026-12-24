from fastapi import APIRouter, Header, HTTPException
import hmac
import os
import re

from App.Core.Models import Incident, IncidentCreate, IncidentUpdate
from App.Core.Utils import uid, now_ms, latlng_to_ward
from App.Services.store import read_incidents, write_incidents

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


def valid_admin_token(candidate: str | None, expected: str | None = None) -> bool:
    configured = os.environ.get("CITY_ADMIN_TOKEN", "") if expected is None else expected
    return isinstance(candidate, str) and isinstance(configured, str) and len(configured) >= 32 and hmac.compare_digest(candidate, configured)


def classify(desc: str) -> str:
    text = desc.lower()
    if re.search(r"(pothole|road|asphalt|crack)", text):
        return "pothole"
    if re.search(r"(street ?light|lamp|dark)", text):
        return "streetlight"
    if re.search(r"(leak|pipe|water|seep)", text):
        return "water-leak"
    if re.search(r"(garbage|bin|trash|waste)", text):
        return "garbage"
    return "garbage"


@router.get("", response_model=dict)
def list_items():
    return {"items": read_incidents()}


@router.post("", response_model=dict, status_code=201)
def create_item(payload: IncidentCreate):
    incident_type = payload.type or classify(payload.description)
    item = Incident(
        id=uid(),
        ward=latlng_to_ward(payload.lat, payload.lng),
        type=incident_type,
        description=payload.description,
        photoUrl=payload.photoUrl,
        lat=payload.lat,
        lng=payload.lng,
        createdAt=now_ms(),
        slaHours=payload.slaHours,
        status="open",
    )
    items = read_incidents()
    items.append(item)
    write_incidents(items)
    return {"ok": True, "item": item}


@router.patch("/{incident_id}", response_model=dict)
def update_item(
    incident_id: str,
    payload: IncidentUpdate,
    x_admin_token: str | None = Header(default=None),
):
    if not valid_admin_token(x_admin_token):
        raise HTTPException(status_code=401, detail="Valid admin token required")
    items = read_incidents()
    try:
        idx = next(i for i, item in enumerate(items) if item.id == incident_id)
    except StopIteration:
        raise HTTPException(status_code=404, detail="Not found")
    data = items[idx].model_dump()
    if payload.status is not None:
        data["status"] = payload.status
    if payload.assignedTo is not None:
        data["assignedTo"] = payload.assignedTo
    items[idx] = Incident(**data)
    write_incidents(items)
    return {"ok": True, "item": items[idx]}
