from django.urls import path
from .views import LoginStep1View, LoginStep2View
from django.urls import path
from .views import LoginStep1View, LoginStep2View, GetCsrfTokenView
from .views import CreateUserView
from .views import LoginStep1View, LoginStep2View, GetCsrfTokenView, CreateUserView, UserListView
from .views import UserDetailView # добавь к импортам


urlpatterns = [
    path('api/auth/login/', LoginStep1View.as_view(), name='login-step1'),
    path('api/auth/verify/', LoginStep2View.as_view(), name='login-step2'),
    path('api/auth/csrf/', GetCsrfTokenView.as_view(), name='get-csrf'),
    path('api/admin/create-user/', CreateUserView.as_view(), name='create-user'),
    path('api/admin/users/', UserListView.as_view(), name='user-list'),
    path('api/admin/users/<int:pk>/', UserDetailView.as_view(), name='user-detail'), 
]