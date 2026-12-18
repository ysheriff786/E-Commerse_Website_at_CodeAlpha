import os
import sys
from pathlib import Path

# Add the Django project directory (contains manage.py and apps) to sys.path.
ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIR = ROOT / "ecommerce"
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ecommerce.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
app = application
handler = application

# On Vercel the filesystem is ephemeral: create/migrate/seed a temp DB on first boot.
if os.environ.get("VERCEL"):
    _db_ready = Path("/tmp/.db_ready")
    if not _db_ready.exists():
        try:
            from django.core.management import call_command
            from django.db import connection

            if not connection.introspection.table_names():
                call_command("migrate", "--noinput", verbosity=0)
                call_command("seed_products")
            _db_ready.touch()
        except Exception:
            pass
