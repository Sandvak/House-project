from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeadCreateView, LeadAdminViewSet, VisitCreateView
from .views import DashboardStatsView 
from .views import ExportLeadsCSVView 




router = DefaultRouter()
router.register(r'leads', LeadAdminViewSet, basename='admin-leads')

urlpatterns = [
    path('api/leads/', LeadCreateView.as_view(), name='lead-create'),
    path('api/visit/', VisitCreateView.as_view(), name='visit-create'),
    path('api/admin/', include(router.urls)),
    path('api/admin/stats/', DashboardStatsView.as_view(), name='admin-stats'),
    path('api/admin/export-csv/', ExportLeadsCSVView.as_view(), name='export-csv'),
]