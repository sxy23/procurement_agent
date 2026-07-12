from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from agent.core import stream

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/chat")
async def chat(request: Request):
    body = await request.json()
    return StreamingResponse(
        stream(body["message"], body.get("token", ""), body["session_id"]),
        media_type="text/event-stream",
    )


@app.get("/health")
def health():
    return {"status": "ok"}
