from pathlib import Path

from fastapi import FastAPI, Query

from radar.core import list_opportunities


def create_app(database: Path | None = None) -> FastAPI:
    app = FastAPI(title="Opportunity Radar", version="0.1.0")
    db_path = database or Path("data/opportunities.sqlite3")

    @app.get("/opportunities")
    def opportunities(keyword: str = Query(default="", max_length=100)):
        return list_opportunities(db_path, keyword)

    return app


app = create_app()
