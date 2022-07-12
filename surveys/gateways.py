from typing import Optional

import httpx

from core import settings


class TestingSystemGateway:
    def __init__(self, base_url: str):
        self._client = httpx.Client(base_url=base_url)

    def login(self):
        result = self._client.post("auth/login/", json={
            "user": {
                "email": settings.SURVEYS_LOGIN,
                "password": settings.SURVEYS_PASSWORD
            }
        })

        # eng errors for gitlab ci possible issues with encoding
        if result.status_code != 200:
            raise ValueError(
                "Can't authorize to test system. Check `SURVEYS_LOGIN` and `SURVEYS_PASSWORD` env variables")

        surveys_token = result.json().get("user").get("token")
        if not surveys_token:
            raise ValueError("Couldn't parse token from test system's authentication response. "
                             "This means that response schema has changed.")

        self._client.headers.update({"Authorization": f"Token {surveys_token}"})

    def __enter__(self):
        self.login()
        return self

    def test_export(self, hash: str, user_id: str=None, child_id: str = None) -> Optional[dict]:
        result = self._client.get(f"core/test-export/{hash}/" + ("" if not user_id else f"?question_user_id={user_id}")
                                  + ("" if not child_id else f"&question_child_id={child_id}"))
        if result.status_code != 200:
            return None

        data = result.json().get('data')
        if not data:
            raise ValueError("Could not parse data from test system's test export response. "
                             "This means that response schema has changed.")

        return data

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False  # raise on error


testing_system_gateway = TestingSystemGateway(base_url=settings.SURVEYS_HOST)
