from __future__ import absolute_import, unicode_literals

from celery import Celery
import os
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zam.settings')

app = Celery('zam')
app.config_from_object(settings, namespace='CELERY')
app.autodiscover_tasks()