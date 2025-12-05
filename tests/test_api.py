"""Integration tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from app.main import app
from app.database import get_session
from app.models import TransformerCache, Payload


@pytest.fixture
def session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session: Session):
    """Create a test client with test database session."""
    def override_get_session():
        yield session
    
    app.dependency_overrides[get_session] = override_get_session
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_health_check(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_payload(client: TestClient):
    """Test creating a payload."""
    payload_data = {
        "list_1": ["first string", "second string"],
        "list_2": ["other string", "another string"]
    }
    
    response = client.post("/payload", json=payload_data)
    
    assert response.status_code == 200
    data = response.json()
    assert "payload_id" in data
    assert "message" in data
    assert len(data["payload_id"]) > 0


def test_create_payload_validation(client: TestClient):
    """Test payload creation validates list lengths."""
    payload_data = {
        "list_1": ["first", "second"],
        "list_2": ["other"]  # Different length
    }
    
    response = client.post("/payload", json=payload_data)
    assert response.status_code == 400


def test_get_payload(client: TestClient):
    """Test retrieving a payload."""
    # First create a payload
    payload_data = {
        "list_1": ["first string", "second string"],
        "list_2": ["other string", "another string"]
    }
    
    create_response = client.post("/payload", json=payload_data)
    assert create_response.status_code == 200
    payload_id = create_response.json()["payload_id"]
    
    # Then retrieve it
    get_response = client.get(f"/payload/{payload_id}")
    assert get_response.status_code == 200
    data = get_response.json()
    assert "output" in data
    assert "FIRST STRING" in data["output"]
    assert "OTHER STRING" in data["output"]


def test_get_payload_not_found(client: TestClient):
    """Test retrieving a non-existent payload."""
    response = client.get("/payload/non-existent-id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_payload_reuse(client: TestClient):
    """Test that same input lists reuse the same payload."""
    payload_data = {
        "list_1": ["test1", "test2"],
        "list_2": ["test3", "test4"]
    }
    
    # Create first payload
    response1 = client.post("/payload", json=payload_data)
    assert response1.status_code == 200
    payload_id1 = response1.json()["payload_id"]
    
    # Create second payload with same data
    response2 = client.post("/payload", json=payload_data)
    assert response2.status_code == 200
    payload_id2 = response2.json()["payload_id"]
    
    # Should return same payload ID
    assert payload_id1 == payload_id2
    
    # Both should return same output
    get_response1 = client.get(f"/payload/{payload_id1}")
    get_response2 = client.get(f"/payload/{payload_id2}")
    
    assert get_response1.json()["output"] == get_response2.json()["output"]

