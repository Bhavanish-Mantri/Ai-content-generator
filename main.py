import os
import json
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="AI Content Generator")

# Allow all origins for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"


class ContentRequest(BaseModel):
    topic: str
    output_type: str
    api_key: str


class ContentResponse(BaseModel):
    blog: str
    linkedin: Optional[str] = None
    summary: Optional[str] = None


async def call_gemini(prompt: str, api_key: str) -> str:
    url = f"{GEMINI_API_URL}?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2048,
        }
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, json=payload)
        if response.status_code != 200:
            detail = response.json().get("error", {}).get("message", "Gemini API error")
            raise HTTPException(status_code=response.status_code, detail=detail)
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


def generate_blog(topic: str) -> str:
    return f"""Write a detailed, well-structured blog post about: "{topic}"

Include:
- An engaging introduction
- 3-4 sections with clear points
- A conclusion

Write in a professional but conversational tone. Plain text only, no markdown."""


def generate_linkedin(blog: str) -> str:
    return f"""Convert this blog post into a LinkedIn post.

Requirements:
- 150-250 words
- Strong opening hook
- 3-5 key takeaways
- End with a question or call-to-action
- Add 5 relevant hashtags at the end

Blog:
{blog[:1500]}"""


def generate_summary(blog: str) -> str:
    return f"""Summarize this blog post in exactly 3 sentences. Be concise and capture the main idea.

Blog:
{blog[:1500]}"""


@app.post("/generate", response_model=ContentResponse)
async def generate(request: ContentRequest):
    if not request.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")
    if not request.api_key.strip():
        raise HTTPException(status_code=400, detail="API key is required.")

    valid_types = {"blog", "linkedin", "summary"}
    requested = {t.strip().lower() for t in request.output_type.split(",")}
    invalid = requested - valid_types
    if invalid:
        raise HTTPException(status_code=400, detail=f"Invalid output_type: {invalid}")

    # Step 1: Always generate blog
    blog = await call_gemini(generate_blog(request.topic), request.api_key)

    # Step 2: LinkedIn if requested
    linkedin = None
    if "linkedin" in requested:
        linkedin = await call_gemini(generate_linkedin(blog), request.api_key)

    # Step 3: Summary if requested
    summary = None
    if "summary" in requested:
        summary = await call_gemini(generate_summary(blog), request.api_key)

    return ContentResponse(blog=blog, linkedin=linkedin, summary=summary)


@app.get("/health")
async def health():
    return {"status": "ok"}


# Serve frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")
