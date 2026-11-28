from django.urls import path
from .views import LoginStep1View, LoginStep2View
from django.urls import path
from .views import LoginStep1View, LoginStep2View, GetCsrfTokenView

urlpatterns = [
    path('api/auth/login/', LoginStep1View.as_view(), name='login-step1'),
    path('api/auth/verify/', LoginStep2View.as_view(), name='login-step2'),
    path('api/auth/csrf/', GetCsrfTokenView.as_view(), name='get-csrf'),
]