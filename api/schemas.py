from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    response: str


class UploadResponse(BaseModel):
    message: str
    filename: str
