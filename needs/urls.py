from django.urls import path

from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("needs/new/", views.register_need, name="register_need"),
    path("needs/suggest/", views.suggest_tags, name="suggest_tags"),
    path("needs/<uuid:public_id>/pool/", views.pool, name="pool"),
]
