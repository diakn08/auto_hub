import os
import sys
from pathlib import Path

# Add the project directory to the sys.path
project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'automarket.settings')

import django
django.setup()

from django.core.wsgi import get_wsgi_application
app = get_wsgi_application()