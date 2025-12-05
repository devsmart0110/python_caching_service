"""Business logic for payload generation and caching."""
import hashlib
import uuid
from typing import List, Tuple
from sqlmodel import Session, select
from app.models import TransformerCache, Payload


def transformer_function(input_string: str) -> str:
    """
    Simulates an external service that transforms strings.
    This function should be cached to avoid redundant calls.
    
    Args:
        input_string: The string to transform
        
    Returns:
        Transformed string (uppercase in this example)
    """
    # Simulate external service transformation
    # In a real scenario, this would call an external API
    return input_string.upper()


def get_or_transform_string(session: Session, input_string: str) -> str:
    """
    Get transformed string from cache or transform and cache it.
    
    Args:
        session: Database session
        input_string: String to transform
        
    Returns:
        Transformed string
    """
    # Check cache first
    statement = select(TransformerCache).where(
        TransformerCache.input_string == input_string
    )
    cached = session.exec(statement).first()
    
    if cached:
        return cached.transformed_string
    
    # Transform and cache
    transformed = transformer_function(input_string)
    cache_entry = TransformerCache(
        input_string=input_string,
        transformed_string=transformed
    )
    session.add(cache_entry)
    session.commit()
    session.refresh(cache_entry)
    
    return transformed


def hash_list(strings: List[str]) -> str:
    """
    Generate a hash for a list of strings for comparison.
    
    Args:
        strings: List of strings to hash
        
    Returns:
        Hash string
    """
    # Sort and join to create consistent hash regardless of order
    # But based on the requirement, lists should be in order, so we'll hash in order
    combined = ",".join(strings)
    return hashlib.sha256(combined.encode()).hexdigest()


def generate_payload(
    session: Session,
    list_1: List[str],
    list_2: List[str]
) -> Tuple[str, str]:
    """
    Generate payload by interleaving transformed strings from two lists.
    Reuses existing payload if the same lists were used before.
    
    Args:
        session: Database session
        list_1: First list of strings
        list_2: Second list of strings
        
    Returns:
        Tuple of (payload_id, output_string)
    """
    # Validate lists have same length
    if len(list_1) != len(list_2):
        raise ValueError("list_1 and list_2 must have the same length")
    
    # Create hashes for lookup
    list_1_hash = hash_list(list_1)
    list_2_hash = hash_list(list_2)
    
    # Check if payload already exists
    statement = select(Payload).where(
        Payload.list_1_hash == list_1_hash,
        Payload.list_2_hash == list_2_hash
    )
    existing_payload = session.exec(statement).first()
    
    if existing_payload:
        return existing_payload.payload_id, existing_payload.output
    
    # Generate new payload
    transformed_list_1 = [
        get_or_transform_string(session, s) for s in list_1
    ]
    transformed_list_2 = [
        get_or_transform_string(session, s) for s in list_2
    ]
    
    # Interleave the transformed strings
    interleaved = []
    for i in range(len(transformed_list_1)):
        interleaved.append(transformed_list_1[i])
        interleaved.append(transformed_list_2[i])
    
    output = ", ".join(interleaved)
    
    # Generate unique payload ID
    payload_id = str(uuid.uuid4())
    
    # Store payload
    payload = Payload(
        payload_id=payload_id,
        list_1_hash=list_1_hash,
        list_2_hash=list_2_hash,
        output=output
    )
    session.add(payload)
    session.commit()
    session.refresh(payload)
    
    return payload_id, output

