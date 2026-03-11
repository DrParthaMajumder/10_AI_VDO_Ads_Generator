# AI Video Ads Generator - Backend

**Developer**: Dr. Partha Majumder

## Overview

The AI Video Ads Generator is a sophisticated FastAPI-based backend service that enables the creation of personalized AI-powered video advertisements. The system integrates multiple AI services including HeyGen for avatar video generation, OpenRouter/Gemini for script generation, and ImageKit for media management. Built with a microservices architecture, it provides robust video generation capabilities with user management, credit system, and asynchronous processing through Inngest.

## Key Features

* **AI-Powered Script Generation**: Uses Google Gemini 3 Flash model via OpenRouter to generate 3 different 30-second video ad scripts
* **Avatar Video Generation**: Integrates with HeyGen API to create personalized avatar videos
* **User Management**: Complete user system with credit-based usage tracking
* **Asynchronous Processing**: Background job processing with Inngest for long-running video generation tasks
* **Media Management**: ImageKit integration for image upload and CDN services
* **Database Storage**: Supabase for data persistence and user management
* **Run long-running HeyGen video generation as an async workflow using Inngest**

## How it works

1) **Script Generation**  
   - Client sends a topic to `POST /generate-scripts`.  
   - FastAPI calls LangChain (OpenRouter → Gemini) and returns a structured list of 3 ad scripts.

2) **Project Persistence**  
   - Client saves the chosen script and metadata via `POST /save-video-script` to the `video_data` table.

3) **Avatar Video Generation (async)**  
   - Client calls `POST /generate-avatar-video-inngest` with `videodata_id`, avatar/voice/background/script.  
   - FastAPI emits an Inngest event (`heygen/video.generate-inngest`) and returns immediately.  
   - Inngest runs a durable 3‑step workflow:
     - `create-avatar-video`: call HeyGen generate → get `video_id`
     - `poll-video-url`: poll HeyGen status until `completed` → get `video_url`
     - `store-in-supabase`: insert into `videos` table with status and URL
   - Client polls `GET /get-video-status?id=<video_data_id>` until status is `completed` or `failed`.

4) **Supporting APIs**  
   - `GET /avatars` and `GET /voices` list HeyGen options.  
   - `POST /upload-imagekit` uploads background images.  
   - User management endpoints (`/users/`) store credits and metadata.

This design avoids HTTP timeouts and keeps the API responsive while long‑running work executes in the background.

## Tech Stack

 - **API**: FastAPI
 - **Server**: Uvicorn
 - **LLM**: LangChain + OpenRouter (Gemini)
 - **DB**: Supabase (Postgres)
 - **Async workflows**: Inngest
 - **Video provider**: HeyGen
 - **Media upload/CDN**: ImageKit

## Architecture Flow

```
Client (Frontend)
   |
   | REST
   v
FastAPI (main.py)
   |
   |-- Routers (app/api/routes/v1/*)
   |-- Services (app/services/*)
   |-- Logging (app/logger/setup.py)
   |-- Error handling (app/exceptions/*)
   |
   |---> OpenRouter/Gemini (script generation)
   |---> HeyGen (avatar video generation)
   |---> ImageKit (image upload)
   |---> Supabase (tables: users, video_data, videos)
   |
   | Inngest endpoint mounted by:
   |   inngest.fast_api.serve(app, inngest_client, [generate_avatar_video_step_inngest])
   v
Inngest Function (inngest_functions.py)
   |
   | Step 1: create-avatar-video (HeyGen generate -> video_id)
   | Step 2: poll-video-url (HeyGen status polling -> final video_url)
   | Step 3: store-in-supabase (insert into videos table)
```

## Key Async Flow (Inngest)

 Your async endpoint `POST /generate-avatar-video-inngest` **does not wait** for HeyGen.
 It emits an Inngest event (`heygen/video.generate-inngest`) and returns immediately.
 The UI can then poll `GET /get-video-status?id=<video_data_id>` to fetch status and the final URL.

## Project Structure

```
backend/
├── main.py                           # FastAPI app entry point
├── requirements.txt                  # Python dependencies
├── .env                              # Environment variables
├── .gitignore
├── readMe.md
├── inngest_functions.py              # Inngest workflow definitions
├── pytest.ini                       # Test configuration
├── tests/                            # Test suite
│   ├── conftest.py
│   └── test_generate_video_script.py
└── app/
    ├── __init__.py
    ├── core/
    │   └── settings.py               # Configuration management
    ├── data/
    │   └── tables.py                 # Database table definitions
    ├── db/                           # Database configurations
    ├── logger/
    │   ├── __init__.py
    │   └── setup.py                  # Logging configuration
    ├── utils/
    │   ├── __init__.py
    │   └── supabase_client.py        # Database client
    ├── exceptions/
    │   ├── __init__.py
    │   ├── errors.py                 # Custom error types
    │   └── handlers.py               # Error handlers
    ├── api/
    │   └── routes/
    │       ├── v1/                   # API v1 routes
    │       │   ├── generate_script_router.py
    │       │   ├── save_video_script_router.py
    │       │   ├── get_video_script_router.py
    │       │   ├── generate_avatar_vdo_and_fetch_url_router.py
    │       │   ├── generate_avatar_vdo_and_fetch_url_Inngest_router.py
    │       │   ├── get_avatar_list_router.py
    │       │   ├── get_voice_list_router.py
    │       │   ├── upload_imagekit_router.py
    │       │   └── user_details_router.py
    │       └── v2/                   # API v2 routes (future)
    └── services/                     # Business logic
        ├── generate_video_script.py  # Script generation
        ├── save_video_script.py      # Script persistence
        ├── get_video_script.py       # Script retrieval
        ├── generate_avatar_vdo_and_fetch_url.py  # Video generation
        ├── generate_avatar_vdo.py    # HeyGen API
        ├── get_video_url.py          # Video status
        ├── get_avatar_list.py        # Avatar management
        ├── get_voice_list.py         # Voice management
        ├── upload_imagekit.py        # Image upload
        ├── user_details.py           # User management
        └── fetch_avatar_vdo.py       # Video utilities
```

## Environment Variables

Required environment variables:
   - `SUPABASE_ANON_KEY` (optional)
 - **LLM (OpenRouter)**
   - `OPENROUTER_API_KEY` (required for script generation)
 - **HeyGen**
   - `HEYGEN_API_KEY` (required for avatar list/voice list/video generation)
 - **ImageKit**
   - `IMAGEKIT_PRIVATE_KEY` (required for uploads)
   - `IMAGEKIT_PUBLIC_KEY` (optional)
   - `IMAGEKIT_URL_ENDPOINT` (optional)
 - **Inngest**
   - `INNGEST_DEV` (set to `1` for local dev mode)
   - `INNGEST_SIGNING_KEY` (required in production; optional in dev when `INNGEST_DEV=1`)
 - **Logging (optional)**
   - `LOG_LEVEL`, `LOG_FORMAT`, `LOG_TO_FILE`, `LOG_DIR`, `LOG_FILE`, `LOG_MAX_BYTES`, `LOG_BACKUP_COUNT`, ...

 ## Install & Run (Local)

 ### 1) Install dependencies

 ```bash
 pip install -r requirements.txt
 ```

 ### 2) Start the FastAPI server

 ```bash
 uvicorn main:app --host 127.0.0.1 --port 8000 --reload
 ```

 ### 3) Start Inngest dev server (for async video generation)

 PowerShell:

 ```powershell
 $env:INNGEST_DEV=1
 npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest --no-discovery
 ```

 Notes:
 - Inngest endpoint is mounted at **`/api/inngest`** by `inngest.fast_api.serve(...)` in `main.py`.
 - In production, you should set `INNGEST_SIGNING_KEY`.

 ## API Endpoints (from code)

 Base URL: `http://127.0.0.1:8000`

 - **Health**
   - `GET /`
 - **Script Generation (LLM)**
   - `POST /generate-scripts`
     - body: `{ "topic": "..." }`
 - **Users (Supabase)**
   - `POST /users/`
   - `GET /users/`
   - `GET /users/email/{email}`
   - `POST /users/{user_id}/deduct-credits?amount=1`
   - `POST /users/{user_id}/add-credits?amount=1`
 - **Video script persistence (Supabase: video_data)**
   - `POST /save-video-script`
   - `GET /get-video-script?id=<uuid>`
 - **HeyGen metadata**
   - `GET /avatars`
   - `GET /voices`
 - **Image Upload (ImageKit)**
   - `POST /upload-imagekit` (multipart form with `file`)
 - **HeyGen video generation (sync)**
   - `POST /generate-avatar-video`
 - **HeyGen video generation (async via Inngest)**
   - `POST /generate-avatar-video-inngest`
   - `GET /get-video-status?id=<video_data_id>`

 ## Data Model (Supabase tables)

 Defined in `app/data/tables.py`:
 - `users`
 - `video_data` (stores topic/script/image_urls/voice_id/avatar_id, keyed by `id`)
 - `videos` (stores HeyGen `heygen_video_id`, `status`, `video_url` linked by `video_data_id`)

 ## Error Handling

 - Custom typed errors in `app/exceptions/errors.py` (e.g., `ValidationError`, `ExternalServiceError`)
 - Central FastAPI handler in `app/exceptions/handlers.py` returns consistent JSON:

 ```json
 {"error": {"code": "...", "message": "...", "details": {}}}
 ```

 ## Logging

 Logging is configured once in `main.py` via `setup_logging()`.
 It supports console and rotating file logs, with optional JSON formatting.

 ## Future Improvements (Production Hardening)

 - **Rate limiting**
   - Protect costly endpoints like `POST /generate-scripts`, `POST /upload-imagekit`, and video generation endpoints.
   - Enforce per-user/per-IP quotas and burst limits.
 - **Authentication & authorization**
   - Validate frontend identity (e.g., Clerk JWT) server-side and map requests to a user.
   - Restrict admin operations and protect internal endpoints.
 - **Idempotency & deduplication**
   - Add idempotency keys for `save-video-script` and video generation requests to prevent duplicate jobs.
   - Ensure `videos` inserts are safe on retries (upsert or unique constraints).
 - **Better job status model**
   - Write an initial `processing` record when a job is accepted.
   - Track progress fields (queued/running/completed/failed) and store error messages consistently.
 - **Webhooks instead of polling (where possible)**
   - If HeyGen supports callbacks/webhooks, prefer push-based updates to reduce polling load.
 - **Timeouts, retries, and circuit breakers**
   - Standardize retry/backoff strategy for external calls.
   - Add circuit breaker behavior for repeated provider failures.
 - **Observability**
   - Add request IDs/correlation IDs across FastAPI + Inngest steps.
   - Export metrics (latency, error rate, provider failures) and dashboards.
 - **Security**
   - Lock down CORS origins in production.
   - Store secrets in a proper secret manager (not in local `.env`).
 - **Testing & CI**
   - Add unit tests for services + router tests for endpoints.
   - Add CI for linting, type checks, and test execution.
---
**Developer**: Dr. Partha Majumder