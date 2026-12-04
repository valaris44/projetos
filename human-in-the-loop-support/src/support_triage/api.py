from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from support_triage.core import review_ticket, submit_ticket


class TicketRequest(BaseModel):
    message: str = Field(min_length=10, max_length=4000)
    ticket_id: str | None = Field(default=None, max_length=100)


class ReviewRequest(BaseModel):
    category: str
    status: str = "reviewed"


def create_app(database: Path | None = None) -> FastAPI:
    app = FastAPI(title="Human-in-the-Loop Support Triage", version="0.1.0")
    db_path = database or Path("data/tickets.sqlite3")

    @app.post("/tickets", status_code=201)
    def create_ticket(request: TicketRequest):
        try:
            return submit_ticket(db_path, request.message, request.ticket_id)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.post("/tickets/{ticket_id}/review")
    def review(ticket_id: str, request: ReviewRequest):
        try:
            updated = review_ticket(db_path, ticket_id, request.category, request.status)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        if not updated:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return {"ticket_id": ticket_id, "status": request.status, "reviewer_category": request.category}

    return app


app = create_app()
