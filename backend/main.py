from uuid import UUID, uuid4
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AI Support Hub")
Status = Literal["open", "in_progress", "resolved"]

class TicketInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    priority: Literal["low", "medium", "high"] = "medium"

class Ticket(TicketInput):
    id: UUID
    status: Status = "open"

class StatusUpdate(BaseModel):
    status: Status

tickets: dict[UUID, Ticket] = {}
lock = Lock()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/tickets", response_model=Ticket, status_code=201)
def create_ticket(data: TicketInput):
    ticket = Ticket(id=uuid4(), **data.model_dump())
    with lock:
        tickets[ticket.id] = ticket
    return ticket

@app.get("/tickets", response_model=list[Ticket])
def list_tickets():
    with lock:
        return list(tickets.values())

@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: UUID):
    with lock:
        ticket = tickets.get(ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    return ticket

@app.patch("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: UUID, data: StatusUpdate):
    with lock:
        if ticket_id not in tickets:
            raise HTTPException(404, "Ticket not found")
        ticket = tickets[ticket_id].model_copy(update={"status": data.status})
        tickets[ticket_id] = ticket
    return ticket
