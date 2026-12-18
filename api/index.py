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

# Bootstrap on Vercel (ephemeral /tmp marker prevents re-running per warm instance).
if os.environ.get("VERCEL"):
    _db_ready = Path("/tmp/.db_ready")
    if not _db_ready.exists():
        try:
            from django.core.management import call_command
            from django.db import connection

            tables = connection.introspection.table_names()
            if not tables:
                call_command("migrate", "--noinput", verbosity=0)
                call_command("seed_products")
            else:
                # Persistent DB: apply any pending migrations.
                call_command("migrate", "--noinput", verbosity=0)

            # Optional: create an admin when credentials are provided via env (not in code).
            admin_pw = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
            admin_user = os.environ.get("DJANGO_SUPERUSER_USERNAME", "admin")
            admin_email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@example.com")
            if admin_pw:
                from django.contrib.auth import get_user_model

                User = get_user_model()
                if not User.objects.filter(username=admin_user).exists():
                    User.objects.create_superuser(admin_user, admin_email, admin_pw)
            _db_ready.touch()
        except Exception:
            pass
