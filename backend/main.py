from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware
from app.logger.setup import setup_logging
from app.exceptions import register_exception_handlers
from app.api.routes.v1 import generate_script_router
from app.services.generate_video_script import generate_video_scripts
import uvicorn
from app.api.routes.v1 import user_details_router
from app.api.routes.v1 import save_video_script_router
from app.api.routes.v1 import get_video_script_router
from app.api.routes.v1 import get_avatar_list_router
from app.api.routes.v1 import get_voice_list_router
from app.api.routes.v1 import upload_imagekit_router
from app.api.routes.v1 import generate_avatar_vdo_and_fetch_url_router
from app.api.routes.v1 import generate_avatar_vdo_and_fetch_url_Inngest_router

import inngest.fast_api

from inngest_functions import inngest_client, generate_avatar_video_step_inngest


setup_logging()


app = FastAPI(
    title="AI Video Script Generator",
    version="1.0.0",
    description="API for generating 30-second video ad scripts using Gemini AI.",
)

register_exception_handlers(app)


# CORS middleware (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this to your frontend URL in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include your router
# app.include_router(generate_script_router.router, prefix="/api/v1", tags=["Video Script Generation"])
app.include_router(generate_script_router.router, tags=["Video Script Generation"])
app.include_router(user_details_router.router, tags=["User Details"])
app.include_router(save_video_script_router.router, tags=["Save Video Script"])
app.include_router(get_video_script_router.router, tags=["Get Video Script"])
app.include_router(get_avatar_list_router.router, tags=["Get Avatar List"])
app.include_router(get_voice_list_router.router, tags=["Get Voice List"])
app.include_router(upload_imagekit_router.router, tags=["Upload ImageKit"])
app.include_router(generate_avatar_vdo_and_fetch_url_router.router, tags=["Generate Avatar Video and Fetch URL"])
app.include_router(generate_avatar_vdo_and_fetch_url_Inngest_router.router, tags=["Generate Avatar Video and Fetch URL Inngest"])


# Inngest endpoint (default: /api/inngest)
inngest.fast_api.serve(app, inngest_client, [generate_avatar_video_step_inngest])


@app.get("/")
def root():
    return {"message": "AI Video Script Generator API is running."}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, workers=1)