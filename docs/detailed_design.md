# Backend Detailed Design - AI Travel Planner

**Version:** 1.0
**Author:** Gemini
**Date:** 2025-10-17

---

## 1. Introduction

This document provides a detailed design for the backend system of the AI Travel Planner. It expands upon the architecture outlined in the `project_plan.md` and serves as a technical guide for implementation. The backend is built with FastAPI, following a modular and service-oriented architecture.

## 2. System Architecture and Philosophy

The backend is designed to be a stateless, scalable, and secure API gateway. Its primary responsibilities are:
-   **Exposing a RESTful API:** Providing clear, documented endpoints for the frontend.
-   **Orchestrating Services:** Integrating and managing calls to external services (Supabase for DB/Auth, various AI and Map APIs).
-   **Handling Business Logic:** Implementing core application logic for trip generation, budget calculation, and data processing.
-   **Ensuring Security:** Managing authentication, authorization, and secure handling of credentials.

## 3. Directory and File Structure Breakdown

The backend follows a structured layout to separate concerns and improve maintainability.

```
backend/
├── app/
│   ├── main.py                 # FastAPI app entry point and middleware configuration.
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/             # API endpoint definitions (the "Controller" layer).
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # Endpoints for user registration, login, logout.
│   │   │   ├── trip.py         # CRUD endpoints for travel plans, AI generation trigger.
│   │   │   ├── budget.py       # Endpoints for budget calculation and expense tracking.
│   │   │   ├── speech.py       # Endpoint to proxy speech-to-text requests.
│   │   │   └── map.py          # Endpoints for map-related queries (POIs, routes).
│   │   └── deps.py             # FastAPI dependencies (e.g., get_current_user, db_session).
│   ├── services/               # Business logic layer.
│   │   ├── __init__.py
│   │   ├── ai_service.py       # Logic for interacting with LLMs (e.g., OpenAI, Qwen) to generate itineraries.
│   │   ├── speech_service.py   # Logic for calling external speech recognition APIs.
│   │   ├── map_service.py      # Logic for interacting with map APIs (e.g., Gaode, Baidu).
│   │   └── budget_service.py   # Logic for budget estimation and analysis.
│   ├── models/                 # Pydantic models for data validation and serialization.
│   │   ├── __init__.py
│   │   ├── trip.py             # Data models for Trip, Itinerary, Day, Event.
│   │   ├── user.py             # Data models for User, Profile.
│   │   └── token.py            # Data models for JWT tokens.
│   ├── core/                   # Core application settings and utilities.
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration management (loading from environment variables).
│   │   ├── security.py         # Password hashing, token creation, and other security functions.
│   │   └── supabase_client.py  # Centralized Supabase client instance.
│   └── requirements.txt        # Python package dependencies.
├── .env.example                # Example environment variables file.
├── Dockerfile                  # Docker configuration for containerization.
└── README.md                   # Instructions for setup and running the backend.
```

### File Descriptions:

-   **`main.py`**: Initializes the FastAPI application, includes API routers, and configures CORS middleware.
-   **`api/routes/*.py`**: Each file defines API endpoints for a specific domain (e.g., `trip.py` handles all `/api/trip/*` routes). They are responsible for request validation (using Pydantic models) and calling the appropriate service-layer functions.
-   **`api/deps.py`**: Contains common dependencies used across routes, such as functions to get the authenticated user from a token or to manage database sessions.
-   **`services/*.py`**: These files contain the core business logic. They are called by the API routes and are responsible for interacting with external APIs and the database (via Supabase). For example, `ai_service.py` will format prompts and send them to an LLM.
-   **`models/*.py`**: Defines the shape of the data using Pydantic. These models are used for request/response validation, ensuring data consistency throughout the application.
-   **`core/config.py`**: Defines a `Settings` class to load all environment variables (API keys, database URLs, etc.) into a single, accessible object.
-   **`core/security.py`**: Handles security-related tasks like creating and verifying JWTs and hashing passwords.
-   **`core/supabase_client.py`**: Initializes and provides a singleton instance of the Supabase client to be used across the application.

## 4. API Endpoint Specification (Initial)

This section defines the primary API endpoints.

### Auth (`/api/auth`)
-   **`POST /register`**: Creates a new user in Supabase.
    -   Request Body: `UserCreate` model (email, password).
    -   Response: `User` model (without password hash).
-   **`POST /login`**: Authenticates a user and returns a JWT.
    -   Request Body: `OAuth2PasswordRequestForm`.
    -   Response: `Token` model (access_token, token_type).

### Trip (`/api/trip`)
-   **`POST /generate`**: Generates a new trip itinerary using the AI service.
    -   Request Body: `TripGenerationRequest` (prompt, user_id).
    -   Response: `Trip` model.
-   **`GET /`**: Retrieves all trips for the authenticated user.
    -   Response: `list[Trip]`.
-   **`GET /{trip_id}`**: Retrieves a single trip by its ID.
    -   Response: `Trip`.
-   **`PUT /{trip_id}`**: Updates an existing trip.
    -   Request Body: `TripUpdate` model.
    -   Response: `Trip`.
-   **`DELETE /{trip_id}`**: Deletes a trip.
    -   Response: `204 No Content`.

### Speech (`/api/speech`)
-   **`POST /stt`**: Converts speech to text.
    -   Request Body: Audio file (e.g., `UploadFile`).
    -   Response: `SpeechToTextResponse` (text).

## 5. Data Models (Pydantic)

-   **`User`**: `id`, `email`, `created_at`.
-   **`Trip`**: `id`, `user_id`, `destination`, `start_date`, `end_date`, `budget`, `notes`, `days: list[Day]`.
-   **`Day`**: `day_number`, `theme`, `events: list[Event]`.
-   **`Event`**: `time`, `description`, `location`, `type` (e.g., 'dining', 'attraction', 'transport').
-   **`Token`**: `access_token`, `token_type`.

## 6. Authentication and Authorization

-   Authentication will be handled using JWTs provided by Supabase Auth or generated by our backend.
-   A dependency in `deps.py` (`get_current_user`) will be used on protected endpoints. This dependency will decode the JWT from the `Authorization` header and fetch the corresponding user from the database.
-   API keys for external services (OpenAI, Gaode, etc.) will be managed via environment variables and loaded by `core/config.py`. They will never be exposed to the client.

---
