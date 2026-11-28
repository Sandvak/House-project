from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeadCreateView, LeadAdminViewSet, VisitCreateView

router = DefaultRouter()
router.register(r'leads', LeadAdminViewSet, basename='admin-leads')

urlpatterns = [
    path('api/leads/', LeadCreateView.as_view(), name='lead-create'),
    path('api/visit/', VisitCreateView.as_view(), name='visit-create'),
    path('api/admin/', include(router.urls)),
]