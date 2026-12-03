import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

from app.services.SessionManager import SessionManager, SessionLimitExceededError


class SessionManagerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.duration = timedelta(minutes=20)
        self.manager = SessionManager(duration=self.duration, max_active_sessions_per_browser=10)
        # redis.asyncio.pipeline() is synchronous; only network I/O is awaited.
        self.redis = MagicMock()
        self.redis.get = AsyncMock()
        self.redis.eval = AsyncMock(return_value=1)
        self.pipeline = MagicMock()
        self.pipeline.execute = AsyncMock(return_value=[1, 1, 1])
        self.redis.pipeline.return_value = self.pipeline
        self.manager._redis = self.redis
        self.now = datetime(2026, 9, 1, tzinfo=timezone.utc)

    def test_same_browser_and_tab_produce_same_session_identifier(self):
        self.assertEqual(self.manager.session_id_for('browser-a', 'tab-a'),
                         self.manager.session_id_for('browser-a', 'tab-a'))

    def test_different_tabs_produce_different_session_identifiers(self):
        self.assertNotEqual(self.manager.session_id_for('browser-a', 'tab-a'),
                            self.manager.session_id_for('browser-a', 'tab-b'))

    def test_different_browsers_are_isolated_even_with_same_tab(self):
        self.assertNotEqual(self.manager.session_id_for('browser-a', 'tab-a'),
                            self.manager.session_id_for('browser-b', 'tab-a'))

    def test_session_identifier_does_not_expose_identifiers(self):
        value = self.manager.session_id_for('browser-a', 'tab-a')
        self.assertNotIn('browser-a', value)
        self.assertNotIn('tab-a', value)
        self.assertEqual(len(value), 64)

    async def test_create_stores_initial_session_with_twenty_minute_ttl(self):
        session = await self.manager.create('browser-a', 'session-1', self.now)
        self.assertIsNone(session.active_project_id)
        self.assertEqual(session.project_ids, [])
        self.assertEqual(session.expires_at, self.now + self.duration)
        self.redis.eval.assert_awaited_once()
        args = self.redis.eval.await_args.args
        self.assertEqual(args[1], 3)
        self.assertEqual(args[2], 'session:session-1')
        self.assertEqual(args[3], 'session-owner:session-1')
        self.assertEqual(args[7], 10)
        self.assertEqual(args[8], 1200)
        self.assertEqual(json.loads(args[9])['session_id'], 'session-1')
        self.assertEqual(args[10], 'session-1')

    async def test_create_rejects_session_limit(self):
        self.redis.eval.return_value = 0
        with self.assertRaises(SessionLimitExceededError):
            await self.manager.create('browser-a', 'session-1', self.now)

    async def test_create_restores_session_created_by_concurrent_request(self):
        self.redis.eval.return_value = 2
        existing = object()
        self.manager.get = AsyncMock(return_value=existing)
        self.assertIs(await self.manager.create('browser-a', 'session-1', self.now), existing)
        self.manager.get.assert_awaited_once_with('session-1', self.now)

    async def test_get_refreshes_ttl_and_expiry(self):
        raw = json.dumps({
            'session_id': 'session-1', 'active_project_id': None,
            'project_ids': [], 'created_at': self.now.isoformat(),
            'expires_at': (self.now + self.duration).isoformat(),
        })
        self.redis.get.side_effect = [raw, 'browser-sessions:hash']
        later = self.now + timedelta(minutes=5)
        session = await self.manager.get('session-1', later)
        self.assertEqual(session.expires_at, later + self.duration)
        self.redis.pipeline.assert_called_once_with(transaction=True)
        self.pipeline.set.assert_any_call('session:session-1', session.model_dump_json(), ex=1200)
        self.pipeline.set.assert_any_call('session-owner:session-1', 'browser-sessions:hash', ex=1200)
        self.pipeline.zadd.assert_called_once_with('browser-sessions:hash', {'session-1': session.expires_at.timestamp()})
        self.pipeline.expire.assert_called_once_with('browser-sessions:hash', 1200)
        self.pipeline.execute.assert_awaited_once()

    async def test_get_missing_session_does_not_write(self):
        self.redis.get.return_value = None
        self.assertIsNone(await self.manager.get('missing', self.now))
        self.redis.pipeline.assert_not_called()

    async def test_get_or_create_restores_existing_session(self):
        expected = object()
        self.manager.get = AsyncMock(return_value=expected)
        self.manager.create = AsyncMock()
        actual = await self.manager.get_or_create('browser-a', 'tab-a', self.now)
        self.assertIs(actual, expected)
        self.manager.create.assert_not_awaited()

    async def test_get_or_create_replaces_expired_session(self):
        self.manager.get = AsyncMock(return_value=None)
        self.manager.create = AsyncMock(return_value='new-session')
        actual = await self.manager.get_or_create('browser-a', 'tab-a', self.now)
        self.assertEqual(actual, 'new-session')
        self.manager.create.assert_awaited_once_with('browser-a', self.manager.session_id_for('browser-a', 'tab-a'), self.now)

    async def test_delete_reports_whether_session_existed(self):
        self.redis.get.return_value = 'browser-sessions:hash'
        self.pipeline.execute.side_effect = [[1, 1, 1], [0, 0, 0]]
        self.assertTrue(await self.manager.delete('session-1'))
        self.assertFalse(await self.manager.delete('session-1'))
        self.pipeline.zrem.assert_called_with('browser-sessions:hash', 'session-1')


if __name__ == '__main__':
    unittest.main()
