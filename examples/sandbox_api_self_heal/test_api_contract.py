"""示例 pytest 用例（故意包含与最新契约不一致的旧断言，用于演示 Sandbox 自愈）。"""

from app_under_test import get_user_profile


def test_get_user_profile_success():
    resp = get_user_profile("USR-1001")
    assert resp["code"] == 200
    # 旧契约字段为 user_name，接口已升级为 username
    assert resp["data"]["user_name"] == "alice_chen"


def test_get_user_profile_invalid_id():
    resp = get_user_profile("BAD-1")
    assert resp["code"] == 400
