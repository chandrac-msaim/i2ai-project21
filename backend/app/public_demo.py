"""Serve the built frontend and real API on one loopback port for a temporary demo.

Run from backend/: uvicorn app.public_demo:create_public_demo --factory --host 127.0.0.1 --port 8012
Expose only this port through the explicitly requested public tunnel. PostgreSQL,
Ollama and Mailpit stay outside that tunnel. The database and JWT settings still
come from the ordinary environment; use a fresh synthetic database and secret.
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles

from app.main import app as portal

ROOT = Path(__file__).resolve().parents[2]


class FrontendFiles(StaticFiles):
    """Support SPA navigation without turning missing assets into successful HTML."""

    async def get_response(self, path: str, scope):
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            # Routes such as /advisor and /schedule/S27 belong to React.
            # Missing JS/CSS/images must remain actual 404s.
            if exc.status_code != 404 or Path(path).suffix or path.startswith("assets/"):
                raise
            return await super().get_response("index.html", scope)


def create_public_demo(frontend_dist: Path | None = None) -> FastAPI:
    dist = frontend_dist or ROOT / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise RuntimeError("Build the frontend first: cd frontend && npm run build")

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        async with portal.router.lifespan_context(portal):
            yield

    demo = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

    @demo.middleware("http")
    async def response_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    demo.mount("/api", portal)
    demo.mount("/", FrontendFiles(directory=dist, html=True))
    return demo


# Uvicorn's --factory keeps importing this module independent of build output.
# Run: uvicorn app.public_demo:create_public_demo --factory --host 127.0.0.1 --port 8012
