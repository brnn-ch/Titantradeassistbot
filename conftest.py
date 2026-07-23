"""Pytest bootstrap.

Runs before any test module is imported, so we can force test mode (which
selects the in-memory user store) and make the project root importable.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

# Force the in-memory backend and a deterministic secret for tests.
os.environ["ENV"] = "test"
os.environ.setdefault(
    "SECRET_KEY", "test-secret-key-for-pytest-0123456789-abcdefghijklmnop"
)
os.environ["GCP_PROJECT_ID"] = ""

# Isolate tests from the developer's real .env (no real OAuth / no real email sending).
os.environ["GOOGLE_CLIENT_ID"] = ""
os.environ["GOOGLE_CLIENT_SECRET"] = ""
os.environ["RESEND_API_KEY"] = ""
# Telegram'ı da boşalt: bildirim gönderimleri (admin/kullanıcı) gerçek ağ çağrısı
# yapmadan no-op döner; webhook gizli doğrulaması varsayılan olarak devre dışı.
os.environ["TELEGRAM_BOT_TOKEN"] = ""
os.environ["TELEGRAM_BOT_USERNAME"] = ""
os.environ["TELEGRAM_WEBHOOK_SECRET"] = ""
os.environ["ADMIN_TELEGRAM_CHAT_ID"] = ""
# Titan AI: gerçek Claude API çağrısı YAPILMAZ (anahtar boş; testler monkeypatch eder).
os.environ["ANTHROPIC_API_KEY"] = ""
