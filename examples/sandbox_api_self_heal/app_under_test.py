"""被测 API 服务模块（模拟接口契约升级：user_name -> username）。"""

from __future__ import annotations

from typing import Any


def get_user_profile(user_id: str) -> dict[str, Any]:
    if not user_id.startswith("USR-"):
        return {"code": 400, "error": "invalid user_id"}
    return {
        "code": 200,
        "data": {
            "user_id": user_id,
            "username": "alice_chen",
            "role": "qa_engineer",
        },
    }
