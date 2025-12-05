# Python Backend: Caching Service

A FastAPI microservice that implements a caching mechanism for generated payloads. The service transforms strings from two input lists, interleaves them, and caches both the transformation results and the final payloads to optimize performance.

## Features

- **POST /payload**: Create a payload from two lists of strings
- **GET /payload/{id}**: Retrieve a payload by its identifier
- **Caching**: Transformer function results are cached to avoid redundant processing
- **Payload Reuse**: Previously generated payloads are reused when the same input lists are provided
- **Database Storage**: SQLite database for persistent caching (can be configured for PostgreSQL)

## Technology Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLModel**: Database ORM built on top of SQLAlchemy and Pydantic
- **SQLite**: Database for storing cached results and payloads
- **Docker**: Containerization for easy deployment

## Project Structure

```
python_assessment/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application and endpoints
│   ├── models.py        # Database models
│   ├── database.py      # Database configuration
│   └── service.py       # Business logic for payload generation
├── requirements.txt     # Python dependencies
├── Dockerfile          # Docker configuration
├── docker-compose.yml  # Docker Compose configuration
├── .dockerignore       # Docker ignore file
├── .gitignore         # Git ignore file
├── pytest.ini         # Pytest configuration
├── tests/              # Test files
│   ├── test_api.py
│   └── test_service.py
└── README.md           # This file
```

## Setup Instructions

### Prerequisites

- Python 3.11 or higher
- Docker (optional, for containerized deployment)

### Local Development

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   cd python_assessment
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`

5. **Access the API documentation**:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Docker Deployment

#### Option 1: Using Docker Compose (Recommended)

1. **Build and run using Docker Compose**:
   ```bash
   docker-compose up --build
   ```

2. **Run in detached mode**:
   ```bash
   docker-compose up -d --build
   ```

3. **Stop the service**:
   ```bash
   docker-compose down
   ```

#### Option 2: Using Docker directly

1. **Build the Docker image**:
   ```bash
   docker build -t caching-service .
   ```

2. **Run the container**:
   ```bash
   docker run -d -p 8000:8000 --name caching-service caching-service
   ```

3. **Access the service**:
   - API: `http://localhost:8000`
   - Documentation: `http://localhost:8000/docs`

## API Endpoints

### POST /payload

Create a new payload from two lists of strings.

**Request Body:**
```json
{
  "list_1": ["first string", "second string", "third string"],
  "list_2": ["other string", "another string", "last string"]
}
```

**Response:**
```json
{
  "payload_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Payload created successfully with ID: 550e8400-e29b-41d4-a716-446655440000"
}
```

### GET /payload/{id}

Retrieve a payload by its identifier.

**Response:**
```json
{
  "output": "FIRST STRING, OTHER STRING, SECOND STRING, ANOTHER STRING, THIRD STRING, LAST STRING"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

## How It Works

1. **Transformer Function**: Simulates an external service that transforms strings (currently converts to uppercase). Results are cached in the database.

2. **Payload Generation**:
   - Takes two lists of strings (must be same length)
   - Transforms each string using the cached transformer function
   - Interleaves the transformed strings: `[list1[0], list2[0], list1[1], list2[1], ...]`
   - Stores the result with a unique identifier

3. **Caching Strategy**:
   - **Transformer Cache**: Individual string transformations are cached to avoid redundant processing
   - **Payload Cache**: Complete payloads are cached and reused when the same input lists are provided (identified by hash)

4. **Database**: SQLite database (`caching_service.db`) stores:
   - `transformer_cache`: Cached transformation results
   - `payloads`: Generated payloads with their identifiers

## Testing

### Automated Tests

Run all tests using pytest:

```bash
# Install dependencies first
pip install -r requirements.txt

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Manual Testing

1. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

2. **Use the interactive API docs:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test endpoints using curl or any HTTP client:**
   ```bash
   # Create a payload
   curl -X POST "http://localhost:8000/payload" \
     -H "Content-Type: application/json" \
     -d '{"list_1": ["hello"], "list_2": ["world"]}'
   
   # Retrieve a payload (replace {id} with actual payload_id)
   curl http://localhost:8000/payload/{id}
   ```

## Notes

- The transformer function currently converts strings to uppercase. In a production environment, this would call an external service.
- The database is SQLite by default. To use PostgreSQL, update `DATABASE_URL` in `app/database.py`.
- Payload identifiers are UUIDs for uniqueness.
- The service automatically creates database tables on startup.

## License

This project is created for assessment purposes.

