import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException, Request, Response

from app.api.routes.project import require_session
from app.api.routes.session import _get_or_create_browser_id
from app.config import settings
from app.schemas.session import SessionResponse


def request_with_cookie(browser_id=None):
    headers = [] if browser_id is None else [
        (b'cookie', f'{settings.session_cookie_name}={browser_id}'.encode())
    ]
    return Request({'type': 'http', 'headers': headers})


class SessionRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_missing_tab_id(self):
        with self.assertRaises(HTTPException) as raised:
            await require_session(request_with_cookie(), None)
        self.assertEqual(raised.exception.status_code, 400)

    async def test_missing_browser_cookie(self):
        with self.assertRaises(HTTPException) as raised:
            await require_session(request_with_cookie(), 'tab-a')
        self.assertEqual(raised.exception.status_code, 401)

    async def test_expired_session(self):
        with patch('app.api.routes.project.session_manager.get', AsyncMock(return_value=None)):
            with self.assertRaises(HTTPException) as raised:
                await require_session(request_with_cookie('browser-a'), 'tab-a')
        self.assertEqual(raised.exception.status_code, 404)

    async def test_returns_session_model(self):
        now = datetime.now(timezone.utc)
        expected = SessionResponse(session_id='session-a', created_at=now,
                                   expires_at=now + timedelta(minutes=20))
        with patch('app.api.routes.project.session_manager.get', AsyncMock(return_value=expected)):
            actual = await require_session(request_with_cookie('browser-a'), 'tab-a')
        self.assertIs(actual, expected)

    def test_production_cookie_is_secure_and_http_only(self):
        response = Response()
        with patch('app.api.routes.session.IS_PRODUCTION', True):
            browser = _get_or_create_browser_id(request_with_cookie(), response)
        self.assertTrue(browser)
        cookie = response.headers['set-cookie'].lower()
        self.assertIn('httponly', cookie)
        self.assertIn('secure', cookie)
        self.assertIn('samesite=lax', cookie)

    def test_existing_cookie_is_reused(self):
        response = Response()
        self.assertEqual(_get_or_create_browser_id(request_with_cookie('existing'), response), 'existing')
        self.assertNotIn('set-cookie', response.headers)
