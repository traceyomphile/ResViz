"""Run backend unit tests with isolated configuration and real app.settings."""
import argparse
import os
from pathlib import Path
import sys
import unittest
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pattern', default='test_*.py')
    args = parser.parse_args()

    # Deliberately do not inherit the developer's production Redis URL or secret.
    # Load only the dedicated fixture values; app.config itself remains real.
    values = dotenv_values(ROOT / '.env.test')
    defaults = {
        'SESSION_SECRET': 'resviz-unit-tests-only-not-a-deployment-secret',
        'REDIS_URL': 'redis://127.0.0.1:6379/15',
        'FRONTEND_URLS': '["http://localhost:5173"]',
        'SESSION_DURATION': 'PT20M',
        'MAX_ACTIVE_SESSIONS_PER_BROWSER': '10',
        'SESSION_COOKIE_NAME': 'resviz_session',
        'ENVIRONMENT': 'test',
    }
    for key, default in defaults.items():
        os.environ[key] = values.get(key) or default

    # Tests import app.config only after the test environment is established.
    suite = unittest.defaultTestLoader.discover(
        str(ROOT / 'tests'), pattern=args.pattern, top_level_dir=str(ROOT)
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())

