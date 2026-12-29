from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agent import ask_agent, approve
from app.database import create_database, get_order

app = FastAPI(title="AI Customer Support Agent")
create_database()


class ChatRequest(BaseModel):
    question: str


class ApprovalRequest(BaseModel):
    approved: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/orders/{order_id}")
def read_order(order_id: int):
    row = get_order(order_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"order_id": row[0], "customer": row[1], "product": row[2], "status": row[3]}


@app.post("/chat")
def chat(request: ChatRequest):
    return {"answer": ask_agent(request.question)}


@app.post("/approve")
def approve_request(request: ApprovalRequest):
    return {"answer": approve(request.approved)}