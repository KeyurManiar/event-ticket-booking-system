from fastapi import FastAPI

app = FastAPI(title="Eventora")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}