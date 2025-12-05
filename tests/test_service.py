"""Unit tests for service layer."""
import pytest
from sqlmodel import Session, SQLModel, create_engine, select
from app.service import (
    transformer_function,
    get_or_transform_string,
    hash_list,
    generate_payload
)
from app.models import TransformerCache, Payload


@pytest.fixture
def session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_transformer_function():
    """Test transformer function converts strings to uppercase."""
    assert transformer_function("hello") == "HELLO"
    assert transformer_function("test string") == "TEST STRING"
    assert transformer_function("MiXeD cAsE") == "MIXED CASE"


def test_get_or_transform_string_caches(session: Session):
    """Test that transformer results are cached."""
    # First call should transform and cache
    result1 = get_or_transform_string(session, "test")
    assert result1 == "TEST"
    
    # Verify it's in cache
    statement = select(TransformerCache).where(TransformerCache.input_string == "test")
    cached = session.exec(statement).first()
    assert cached is not None
    assert cached.transformed_string == "TEST"
    
    # Second call should use cache
    result2 = get_or_transform_string(session, "test")
    assert result2 == "TEST"
    
    # Verify only one cache entry exists
    all_cached = session.exec(statement).all()
    assert len(all_cached) == 1


def test_hash_list():
    """Test list hashing function."""
    list1 = ["a", "b", "c"]
    list2 = ["a", "b", "c"]
    list3 = ["x", "y", "z"]
    
    hash1 = hash_list(list1)
    hash2 = hash_list(list2)
    hash3 = hash_list(list3)
    
    # Same lists should produce same hash
    assert hash1 == hash2
    # Different lists should produce different hash
    assert hash1 != hash3


def test_generate_payload(session: Session):
    """Test payload generation."""
    list_1 = ["first", "second"]
    list_2 = ["third", "fourth"]
    
    payload_id, output = generate_payload(session, list_1, list_2)
    
    # Verify payload ID is generated
    assert payload_id is not None
    assert len(payload_id) > 0
    
    # Verify output is interleaved
    assert output == "FIRST, THIRD, SECOND, FOURTH"
    
    # Verify payload is stored
    statement = select(Payload).where(Payload.payload_id == payload_id)
    stored = session.exec(statement).first()
    assert stored is not None
    assert stored.output == output


def test_generate_payload_reuses_existing(session: Session):
    """Test that payload generation reuses existing payloads."""
    list_1 = ["a", "b"]
    list_2 = ["c", "d"]
    
    # Generate first payload
    payload_id1, output1 = generate_payload(session, list_1, list_2)
    
    # Generate second payload with same lists
    payload_id2, output2 = generate_payload(session, list_1, list_2)
    
    # Should return same payload ID and output
    assert payload_id1 == payload_id2
    assert output1 == output2
    
    # Verify only one payload exists in database
    statement = select(Payload)
    all_payloads = session.exec(statement).all()
    assert len(all_payloads) == 1


def test_generate_payload_validates_length(session: Session):
    """Test that payload generation validates list lengths."""
    list_1 = ["a", "b"]
    list_2 = ["c"]  # Different length
    
    with pytest.raises(ValueError, match="same length"):
        generate_payload(session, list_1, list_2)

