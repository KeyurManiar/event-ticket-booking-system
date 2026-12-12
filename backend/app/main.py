from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.events import router as event_router
from app.routers.bookings import router as booking_router


app = FastAPI(title="Eventora")

app.include_router(auth_router)
app.include_router(event_router)
app.include_router(booking_router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}