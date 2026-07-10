
from pydantic import BaseModel
class BoardingSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_number: str
    room_size: str
    price_per_day: float
    status: str




class BoardingSlotCreate(BaseModel):
    slot_number: str
    room_size: str
    price_per_day: float = Field(gt=0)
    status: str

    @field_validator("room_size")
    def validate_room_size(cls, v):
        if v not in ["SMALL", "MEDIUM", "LARGE"]:
            raise ValueError("Invalid room size")
        return v

    @field_validator("status")
    def validate_status(cls, v):
        if v not in ["VACANT", "OCCUPIED"]:
            raise ValueError("Invalid status")
        return v
    
    class BoardingSlotUpdate(BaseModel):
    slot_number: Optional[str] = None
    room_size: Optional[str] = None
    price_per_day: Optional[float] = Field(default=None, gt=0)
    status: Optional[str] = None

    @field_validator("room_size")
    def validate_room_size(cls, v):
        if v is not None and v not in ["SMALL", "MEDIUM", "LARGE"]:
            raise ValueError("Invalid room size")
        return v

    @field_validator("status")
    def validate_status(cls, v):
        if v is not None and v not in ["VACANT", "OCCUPIED"]:
            raise ValueError("Invalid status")
        return v