from fastapi import APIRouter
from pydantic import BaseModel
from config import settings
from supabase_client import get_table


router = APIRouter(prefix="/gamification", tags=["gamification"])


class UpdateProgressRequest(BaseModel):
    user_id: str
    xp_delta: int = 0
    streak_delta: int = 0
    completed_quest: str | None = None


class GamificationState(BaseModel):
    xp: int
    level: int
    streak: int
    badges: list[str]


def _level_from_xp(xp: int) -> int:
    # Simple progression: level up every 500 XP
    return max(1, xp // 500 + 1)


@router.post("/update", response_model=GamificationState)
def update_progress(payload: UpdateProgressRequest):
    table = get_table("gamification")

    existing = table.select("*").eq("user_id", payload.user_id).execute()
    if existing.data:
        row = existing.data[0]
        xp = row.get("xp", 0) + payload.xp_delta
        streak = row.get("streak", 0) + payload.streak_delta
        badges = row.get("badges", []) or []
    else:
        xp = payload.xp_delta
        streak = payload.streak_delta
        badges: list[str] = []

    level = _level_from_xp(xp)

    if payload.completed_quest:
        quest_badge = f"Quest: {payload.completed_quest}"
        if quest_badge not in badges:
            badges.append(quest_badge)

    upsert_payload = {
        "user_id": payload.user_id,
        "xp": xp,
        "streak": streak,
        "level": level,
        "badges": badges,
    }
    table.upsert(upsert_payload).execute()

    return GamificationState(xp=xp, level=level, streak=streak, badges=badges)

