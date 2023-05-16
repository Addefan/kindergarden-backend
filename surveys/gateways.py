from typing import Optional

import httpx

from core import settings


class TestingSystemGateway:
    def __init__(self, base_url: str):
        if base_url:
            self._client = httpx.Client(base_url=base_url, follow_redirects=True)
        else:
            self._client = None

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
                f"Can't authorize to test system. {result.status_code} {result.text} Check `SURVEYS_LOGIN`={settings.SURVEYS_LOGIN} and `SURVEYS_PASSWORD`={settings.SURVEYS_PASSWORD} env variables")

        surveys_token = result.json().get("user").get("token")
        if not surveys_token:
            raise ValueError("Couldn't parse token from test system's authentication response. "
                             "This means that response schema has changed.")

        self._client.headers.update({"Authorization": f"Token {surveys_token}"})

    def __enter__(self):
        self.login()
        return self

    def test_export(self, hash: str, session_start: str = None, user_id: str = None, child_id: str = None) -> Optional[dict]:
        params = {}
        if session_start:
            params['session_start'] = session_start
        if user_id:
            params['question_user_id'] = user_id
        if child_id:
            params['question_child_id'] = child_id

        result = self._client.get(f"core/test-export/{hash}/", params=params)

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
