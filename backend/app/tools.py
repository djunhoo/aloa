"""로스트아크 Open API 툴 — Gemini function calling이 자동 호출한다."""
import os
import httpx

BASE = "https://developer-lostark.game.onstove.com"


def get_character_info(character_name: str) -> dict:
    """로스트아크 캐릭터의 전투 정보를 조회한다.
    캐릭터 이름(닉네임)을 받아 직업, 아이템 레벨, 서버, 길드, 칭호 등을 반환한다.

    Args:
        character_name: 조회할 로스트아크 캐릭터 이름(한글 닉네임)
    """
    token = os.environ.get("LOSTARK_API_KEY")
    if not token:
        return {"error": "로아 API 키가 설정되지 않아 캐릭터 조회를 할 수 없습니다."}
    try:
        r = httpx.get(
            f"{BASE}/armories/characters/{character_name}/profiles",
            headers={"authorization": f"bearer {token}", "accept": "application/json"},
            timeout=10,
        )
    except Exception as e:
        return {"error": f"요청 실패: {e}"}

    if r.status_code == 404 or r.text in ("", "null"):
        return {"error": f"'{character_name}' 캐릭터를 찾을 수 없습니다."}
    if r.status_code != 200:
        return {"error": f"조회 실패(HTTP {r.status_code})"}

    d = r.json() or {}
    return {
        "name": d.get("CharacterName"),
        "server": d.get("ServerName"),
        "class": d.get("CharacterClassName"),
        "itemLevel": d.get("ItemMaxLevel"),
        "expeditionLevel": d.get("ExpeditionLevel"),
        "guild": d.get("GuildName"),
        "title": d.get("Title"),
    }
