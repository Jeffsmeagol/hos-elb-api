from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TripViewSet, SystemViewSet

router = DefaultRouter()
router.register(r'trips', TripViewSet, basename='trip')
router.register(r'system', SystemViewSet, basename='system')

urlpatterns = [
    path('', include(router.urls)),
]