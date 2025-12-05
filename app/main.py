"""FastAPI application for caching service."""
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session
from typing import List
from pydantic import BaseModel

from app.database import get_session, init_db
from app.service import generate_payload
from app.models import Payload, TransformerCache  # Import models to register them


app = FastAPI(
    title="Caching Service",
    description="A FastAPI microservice for caching generated payloads",
    version="1.0.0"
)


# Initialize database on startup
@app.on_event("startup")
def on_startup():
    """Initialize database tables on application startup."""
    init_db()


class PayloadRequest(BaseModel):
    """Request model for creating a payload."""
    list_1: List[str]
    list_2: List[str]


class PayloadResponse(BaseModel):
    """Response model for payload creation."""
    payload_id: str
    message: str


class PayloadOutput(BaseModel):
    """Response model for payload retrieval."""
    output: str


@app.post("/payload", response_model=PayloadResponse)
def create_payload(
    request: PayloadRequest,
    session: Session = Depends(get_session)
) -> PayloadResponse:
    """
    Create a payload from two lists of strings.
    
    The strings are transformed and interleaved. Results are cached
    to avoid redundant transformations and payload generation.
    
    Args:
        request: PayloadRequest containing list_1 and list_2
        session: Database session
        
    Returns:
        PayloadResponse with payload_id and confirmation message
    """
    try:
        payload_id, _ = generate_payload(
            session=session,
            list_1=request.list_1,
            list_2=request.list_2
        )
        return PayloadResponse(
            payload_id=payload_id,
            message=f"Payload created successfully with ID: {payload_id}"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/payload/{payload_id}", response_model=PayloadOutput)
def get_payload(
    payload_id: str,
    session: Session = Depends(get_session)
) -> PayloadOutput:
    """
    Retrieve a payload by its identifier.
    
    Args:
        payload_id: The identifier of the payload to retrieve
        session: Database session
        
    Returns:
        PayloadOutput containing the interleaved transformed strings
        
    Raises:
        HTTPException: If payload not found
    """
    from sqlmodel import select
    
    statement = select(Payload).where(Payload.payload_id == payload_id)
    payload = session.exec(statement).first()
    
    if not payload:
        raise HTTPException(
            status_code=404,
            detail=f"Payload with ID {payload_id} not found"
        )
    
    return PayloadOutput(output=payload.output)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

