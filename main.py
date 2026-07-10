from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional
from datetime import datetime

from database import Base, engine, get_db
from models import BoardingSlot

Base.metadata.create_all(bind=engine)

app = FastAPI()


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


class BoardingSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_number: str
    room_size: str
    price_per_day: float
    status: str


def response(statusCode, message, error, data, path):
    return {
        "statusCode": statusCode,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/boarding-slots")
def create_slot(slot: BoardingSlotCreate, db: Session = Depends(get_db)):
    try:
        exist = db.query(BoardingSlot).filter(
            BoardingSlot.slot_number == slot.slot_number
        ).first()

        if exist:
            return response(
                400,
                "Slot number already exists",
                "Bad Request",
                None,
                "/boarding-slots"
            )

        new_slot = BoardingSlot(**slot.model_dump())

        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return response(
            201,
            "Thêm khoang lưu trú thành công",
            None,
            BoardingSlotResponse.model_validate(new_slot).model_dump(),
            "/boarding-slots"
        )

    except Exception:
        db.rollback()
        return response(
            500,
            "Internal Server Error",
            "Server Error",
            None,
            "/boarding-slots"
        )


@app.get("/boarding-slots")
def get_all_slots(db: Session = Depends(get_db)):
    slots = db.query(BoardingSlot).all()

    data = [
        BoardingSlotResponse.model_validate(slot).model_dump()
        for slot in slots
    ]

    return response(
        200,
        "Lấy danh sách thành công",
        None,
        data,
        "/boarding-slots"
    )
    @app.get("/boarding-slots/{slot_id}")
def get_slot(slot_id: int, db: Session = Depends(get_db)):
    slot = db.query(BoardingSlot).filter(
        BoardingSlot.id == slot_id
    ).first()

    if not slot:
        return response(
            404,
            "Boarding slot not found",
            "Not Found",
            None,
            f"/boarding-slots/{slot_id}"
        )

    return response(
        200,
        "Lấy thông tin thành công",
        None,
        BoardingSlotResponse.model_validate(slot).model_dump(),
        f"/boarding-slots/{slot_id}"
    )


@app.put("/boarding-slots/{slot_id}")
def update_slot(
    slot_id: int,
    update_data: BoardingSlotUpdate,
    db: Session = Depends(get_db)
):
    try:
        slot = db.query(BoardingSlot).filter(
            BoardingSlot.id == slot_id
        ).first()

        if not slot:
            return response(
                404,
                "Boarding slot not found",
                "Not Found",
                None,
                f"/boarding-slots/{slot_id}"
            )

        data = update_data.model_dump(exclude_unset=True)

        if "slot_number" in data:
            exist = db.query(BoardingSlot).filter(
                BoardingSlot.slot_number == data["slot_number"],
                BoardingSlot.id != slot_id
            ).first()

            if exist:
                return response(
                    400,
                    "Slot number already exists",
                    "Bad Request",
                    None,
                    f"/boarding-slots/{slot_id}"
                )

        for key, value in data.items():
            setattr(slot, key, value)

        db.commit()
        db.refresh(slot)

        return response(
            200,
            "Cập nhật khoang lưu trú thành công",
            None,
            BoardingSlotResponse.model_validate(slot).model_dump(),
            f"/boarding-slots/{slot_id}"
        )

    except Exception:
        db.rollback()
        return response(
            500,
            "Internal Server Error",
            "Server Error",
            None,
            f"/boarding-slots/{slot_id}"
        )


@app.delete("/boarding-slots/{slot_id}")
def delete_slot(slot_id: int, db: Session = Depends(get_db)):
    try:
        slot = db.query(BoardingSlot).filter(
            BoardingSlot.id == slot_id
        ).first()

        if not slot:
            return response(
                404,
                "Boarding slot not found",
                "Not Found",
                None,
                f"/boarding-slots/{slot_id}"
            )

        db.delete(slot)
        db.commit()

        return response(
            200,
            "Xóa khoang lưu trú thành công",
            None,
            None,
            f"/boarding-slots/{slot_id}"
        )

    except Exception:
        db.rollback()
        return response(
            500,
            "Internal Server Error",
            "Server Error",
            None,
            f"/boarding-slots/{slot_id}"
        )