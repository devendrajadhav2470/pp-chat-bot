from pydantic import BaseModel


class LLMResponse(BaseModel):
    response: str


class HealthResponse(BaseModel):
    status: bool

