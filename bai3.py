from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

desks = [
    {"id": 1, "desk_number": "DSK-A-01", "zone": "Zone A - Quiet Space", "price_per_day": 150000.0, "status": "AVAILABLE"},
    {"id": 2, "desk_number": "DSK-B-02", "zone": "Zone B - Creative", "price_per_day": 200000.0, "status": "AVAILABLE"},
    {"id": 3, "desk_number": "DSK-C-03", "zone": "Zone C - Panoramic", "price_per_day": 250000.0, "status": "MAINTENANCE"}
]

bookings = [
    {"id": 1, "desk_id": 1, "customer_name": "Nguyen Van A", "booking_date": "2026-07-01", "payment_status": "PAID"}
]

class Desk(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(gt=0)
    status: str

class Booking(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: str

@app.post("/desks", status_code=201)
def create_desk(desk: Desk):
    if any(d["desk_number"] == desk.desk_number for d in desks):
        raise HTTPException(400, "Desk number already exists")
    if desk.status not in ["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]:
        raise HTTPException(400, "Invalid status")
    new_desk = {**desk.model_dump(), "id": len(desks) + 1}
    desks.append(new_desk)
    return new_desk

@app.get("/desks")
def get_desks(zone_keyword: str = "", max_price: float = 0, status: str = ""):
    result = desks
    if zone_keyword:
        result = [d for d in result if zone_keyword.lower() in d["zone"].lower()]
    if max_price > 0:
        result = [d for d in result if d["price_per_day"] <= max_price]
    if status:
        result = [d for d in result if d["status"] == status]
    return result

@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):
    desk = next((d for d in desks if d["id"] == desk_id), None)
    if not desk:
        raise HTTPException(404, "Desk not found")
    return desk

@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, desk: Desk):
    if any(d["id"] != desk_id and d["desk_number"] == desk.desk_number for d in desks):
        raise HTTPException(400, "Desk number already exists")
    if desk.status not in ["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]:
        raise HTTPException(400, "Invalid status")
    for d in desks:
        if d["id"] == desk_id:
            d.update(desk.model_dump())
            return d
    raise HTTPException(404, "Desk not found")

@app.delete("/desks/{desk_id}", status_code=204)
def delete_desk(desk_id: int):
    desk = next((d for d in desks if d["id"] == desk_id), None)
    if not desk:
        raise HTTPException(404, "Desk not found")
    desks.remove(desk)

@app.post("/bookings", status_code=201)
def create_booking(booking: Booking):
    desk = next((d for d in desks if d["id"] == booking.desk_id), None)
    if not desk:
        raise HTTPException(404, "Desk not found")
    if desk["status"] != "AVAILABLE":
        raise HTTPException(400, "Desk is not available")
    if booking.payment_status not in ["PENDING", "PAID", "CANCELLED"]:
        raise HTTPException(400, "Invalid payment status")
    if any(b["desk_id"] == booking.desk_id and b["booking_date"] == booking.booking_date for b in bookings):
        raise HTTPException(400, "Desk already booked on this date")
    new_booking = {**booking.model_dump(), "id": len(bookings) + 1}
    bookings.append(new_booking)
    return new_booking

@app.get("/bookings")
def get_bookings():
    return bookings
