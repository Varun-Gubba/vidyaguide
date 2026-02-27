from typing import Any

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from config import settings
from supabase_client import get_table


router = APIRouter(prefix="/resume", tags=["resume"])


class ResumeAnalysisRequest(BaseModel):
    user_id: str
    resume_text: str
    target_role: str | None = None


class SkillGap(BaseModel):
    skill: str
    level: str
    priority: int


class ResumeAnalysisResponse(BaseModel):
    summary: str
    strengths: list[str]
    weaknesses: list[str]
    missing_skills: list[SkillGap]
    recommendations: list[str]


async def _call_openai(system_prompt: str, user_prompt: str) -> str:
    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY not configured.")

    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": "gpt-4.1-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.4,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail="OpenAI resume analysis failed.")

    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    return content


@router.post("/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume(payload: ResumeAnalysisRequest):
    user_prompt = f"""
    Resume:
    {payload.resume_text}

    Target role: {payload.target_role or "General software / tech role"}

    Extract:
    - 1-paragraph summary
    - bullet list of strengths
    - bullet list of weaknesses
    - 8-12 missing skills as JSON with fields: skill, level (beginner/intermediate/advanced), priority (1-5)
    - 5-8 actionable recommendations
    """
    system_prompt = (
        "You are an expert career coach and resume analyst. "
        "Respond in strict JSON with keys: summary, strengths, weaknesses, missing_skills, recommendations."
    )

    content = await _call_openai(system_prompt, user_prompt)

    import json

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse AI response.")

    # Persist snapshot to Supabase
    get_table("resume_analyses").insert(
        {
            "user_id": payload.user_id,
            "resume_text": payload.resume_text,
            "target_role": payload.target_role,
            "analysis": data,
        }
    ).execute()

    return ResumeAnalysisResponse(
        summary=data.get("summary", ""),
        strengths=data.get("strengths", []),
        weaknesses=data.get("weaknesses", []),
        missing_skills=[SkillGap(**s) for s in data.get("missing_skills", [])],
        recommendations=data.get("recommendations", []),
    )

