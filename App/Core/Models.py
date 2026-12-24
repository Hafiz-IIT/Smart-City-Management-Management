from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator
from typing import Literal, Optional

Ward = Literal['A', 'B', 'C']
SensorType = Literal['traffic', 'aqi', 'waste', 'noise']
IncidentType = Literal['pothole', 'streetlight', 'water-leak', 'garbage']
IncidentStatus = Literal['open', 'assigned', 'resolved', 'expired']


class SensorReading(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=120)
    type: SensorType
    lat: float = Field(ge=-90, le=90, allow_inf_nan=False)
    lng: float = Field(ge=-180, le=180, allow_inf_nan=False)
    value: float = Field(allow_inf_nan=False)
    ward: Ward
    ts: int = Field(ge=0)


class Incident(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=120)
    ward: Ward
    type: IncidentType
    description: str = Field(min_length=3, max_length=2000)
    photoUrl: Optional[HttpUrl] = None
    lat: float = Field(ge=-90, le=90, allow_inf_nan=False)
    lng: float = Field(ge=-180, le=180, allow_inf_nan=False)
    createdAt: int = Field(ge=0)
    slaHours: int = Field(default=24, ge=1, le=168, strict=True)
    status: IncidentStatus = 'open'
    assignedTo: Optional[str] = Field(default=None, min_length=1, max_length=120)

    @field_validator("assignedTo")
    @classmethod
    def normalize_assignee(cls, value):
        if value is not None and not value.strip():
            raise ValueError("assignedTo must not be blank")
        return value.strip() if value is not None else None


class IncidentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str = Field(min_length=3, max_length=2000)
    type: Optional[IncidentType] = None
    lat: float = Field(ge=-90, le=90, allow_inf_nan=False)
    lng: float = Field(ge=-180, le=180, allow_inf_nan=False)
    photoUrl: Optional[HttpUrl] = None
    slaHours: int = Field(default=24, ge=1, le=168, strict=True)


class IncidentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Optional[IncidentStatus] = None
    assignedTo: Optional[str] = Field(default=None, min_length=1, max_length=120)

    @field_validator("assignedTo")
    @classmethod
    def normalize_assignee(cls, value):
        if value is not None and not value.strip():
            raise ValueError("assignedTo must not be blank")
        return value.strip() if value is not None else None

    @model_validator(mode="after")
    def require_change(self):
        if self.status is None and self.assignedTo is None:
            raise ValueError("at least one update field is required")
        return self
