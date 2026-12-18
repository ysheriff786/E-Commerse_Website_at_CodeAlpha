"""
WSGI config for ecommerce project.

It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
import sys
from pathlib import Path

# Ensure the Django project package (the one containing manage.py/apps) is on sys.path.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent  # .../ecommerce (contains manage.py)
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
app = application  # Vercel looks for "app"

# On Vercel the filesystem is ephemeral: create/migrate/seed a temp DB on first boot.
if os.environ.get('VERCEL'):
    try:
        from django.core.management import call_command
        from django.db import connection
        # Run migrations if the DB has no tables yet.
        tables = connection.introspection.table_names()
        if not tables:
            call_command('migrate', '--noinput', verbosity=0)
            call_command('seed_products')
    except Exception:
        # Don't crash the whole function on boot-time setup issues; the app will
        # still start and surface errors on requests if something is wrong.
        pass
