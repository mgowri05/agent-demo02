from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional


class ResponseTypeEnum(str, Enum):
    PROCESSING = "processing"
    STREAM = "stream"
    AI_RESPONSE_COMPLETE = "ai_response_complete"
    ERROR = "error"
    CONNECTION_SUCCESS = "connection_success"


class AgentResponse(BaseModel):
    sessionId: Optional[str] = Field("", description="Session tracking ID")
    responseType: ResponseTypeEnum = Field(
        description="Type of response from the AI system"
    )
    message: str = Field(
        description="AI-generated response or system message in markdown string format"
    )
    suggestions: List[str] = Field(
        default_factory=list, description="List of suggested follow-up questions"
    )
