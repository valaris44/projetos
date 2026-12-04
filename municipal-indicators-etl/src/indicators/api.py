from pathlib import Path

from fastapi import FastAPI, Query

from indicators.core import query_records


def create_app(database: Path | None = None) -> FastAPI:
    app = FastAPI(title="Municipal Indicators API", version="0.1.0")
    db_path = database or Path("data/indicators.sqlite3")

    @app.get("/indicators")
    def indicators(municipality_id: str | None = Query(default=None, max_length=20)):
        return query_records(db_path, municipality_id)

    return app


app = create_app()
