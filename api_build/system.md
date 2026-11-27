# Travel AI System Documentation

## Overview
This is a Travel AI system built with FastAPI backend and MongoDB for data storage. It provides a conversational interface for trip planning, including destination selection, itinerary generation, hotel recommendations, and cost calculations.

## Data Flow from Input Context to Output

### High-Level Flow
1. **User Input**: User sends a message via the `/chat` endpoint
2. **Intent Extraction**: System analyzes the message to understand user intent
3. **State Management**: Trip state is updated based on extracted information
4. **Processing**: Depending on the current stage, relevant services are called
5. **Response Generation**: AI generates appropriate responses and UI elements
6. **Output**: JSON response with reply text, UI type, and updated context

### Detailed Flow

#### 1. Input Reception (`main.py`)
- **Endpoint**: `/chat` (POST)
- **Input**: `messages` (list of chat messages), `context` (optional trip state)
- **Processing**: Initializes MasterController if needed, forwards to `process_request`

#### 2. Master Controller Processing (`master_controller.py`)
- **State Loading**: Loads or initializes TripState from context
- **Intent Extraction**: Uses IntentExtractor to analyze the latest message
- **State Machine Logic**:
  - **collecting_basic**: Gathers destination, days, companions, budget
  - **planning_daily**: Plans day-by-day itinerary with activities, spots, hotels
  - **finalizing**: Generates final report and cost calculation

#### 3. Service Integration
- **RagService**: Searches for spots and hotels using vector search and MongoDB
- **PlanningService**: Generates detailed trip reports using AI
- **FinanceService**: Calculates trip costs based on parameters

#### 4. Output Generation
- **Response Format**: 
  ```json
  {
    "reply": "Response text",
    "ui_type": "none|options|spot_cards|hotel_cards",
    "ui_data": {...},
    "context": {...}
  }
  ```

## File Functions

### Backend Core
- **`main.py`**: Main FastAPI application entry point. Defines chat endpoint, initializes services, includes API routers for provinces and spots.
- **`chat_engine/master_controller.py`**: Core chat logic orchestrator. Manages conversation state machine, coordinates between services, generates responses.
- **`chat_engine/intent_extractor.py`**: Analyzes user messages to detect intent and extract key information (destination, days, budget, etc.).
- **`chat_engine/models.py`**: Pydantic models for TripState and DayDetail data structures.
- **`chat_engine/static_data.py`**: Static UI options for chat interface (days, budget levels, companions, etc.).

### Services
- **`chat_engine/rag_service.py`**: Retrieval-Augmented Generation service. Searches spots and hotels using vector embeddings and MongoDB queries.
- **`chat_engine/planning_service.py`**: Generates detailed trip itineraries and final reports using AI prompts.
- **`chat_engine/finance_service.py`**: Calculates trip costs based on days, companions, and budget levels.

### Data Management
- **`core/mongo_manager.py`**: MongoDB connection manager for listings, staging data, and general operations.
- **`core/spots_mongo_manager.py`**: Specialized MongoDB manager for spots and provinces data.
- **`utils/vector_search.py`**: Vector search utilities using HuggingFace embeddings and MongoDB Atlas Vector Search.

### API Routes
- **`routes/provinces.py`**: API endpoints for province data (featured provinces, all provinces, province details).
- **`routes/spots.py`**: API endpoints for spot data (featured spots, spot details, spots by province).

### Utilities
- **`utils/embedding_utils.py`**: Embedding-related utilities (not read in detail).
- **`utils/json_utils.py`**: JSON processing utilities (not read in detail).
- **`utils/normalization.py`**: Text normalization utilities (not read in detail).
- **`utils/reality_check.py`**: Reality check utilities (not read in detail).
- **`utils/vector_search.py`**: Vector search implementation (detailed above).

## Key Components

### State Machine Stages
1. **collecting_basic**: Initial information gathering
2. **planning_daily**: Day-by-day planning with activities and hotels
3. **finalizing**: Report generation and cost calculation

### Data Sources
- **MongoDB Collections**:
  - `spots_detailed`: Detailed spot information
  - `provinces_info`: Province metadata
  - `listings`: Hotel/accommodation data
  - `staginglistings`: Raw crawled data
  - `knowledge_vector`: Vector embeddings for search

### AI Integration
- **FPT AI**: Used for chat responses, location resolution, and report generation
- **Vector Search**: Local Vietnamese SBERT model for semantic search
- **Embedding Model**: `keepitreal/vietnamese-sbert` for text embeddings

## External Dependencies
- **FastAPI**: Web framework
- **MongoDB**: Primary database
- **OpenAI/FPT API**: AI language model
- **HuggingFace Transformers**: Embedding model
- **PyMongo**: MongoDB driver
- **LangChain**: Vector search integration
