import os
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

from grounded_assistant.core import answer_question


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


def create_app(database: Path | None = None) -> FastAPI:
    app = FastAPI(title="Grounded Docs Assistant", version="0.1.0")
    db_path = database or Path("data/knowledge.sqlite3")

    @app.post("/ask")
    def ask(request: QuestionRequest):
        return answer_question(request.question, db_path, os.getenv("OPENAI_API_KEY"), os.getenv("OPENAI_MODEL", "gpt-4o-mini"))

    return app


app = create_app()
