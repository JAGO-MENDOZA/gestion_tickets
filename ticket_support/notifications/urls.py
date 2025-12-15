"""
URLs for notifications app.
"""
from django.urls import path

from .views import EmailLogListView, websocket_demo_view

app_name = "notifications"

urlpatterns = [
    path("emails/", EmailLogListView.as_view(), name="email_logs"),
    path("websocket-demo/", websocket_demo_view, name="websocket-demo"),
]

