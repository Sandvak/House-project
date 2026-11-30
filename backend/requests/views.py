from rest_framework import generics, permissions, viewsets, status
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Lead, Visit
from .serializers import LeadSerializer
from .serializers import LeadAdminSerializer
from rest_framework.permissions import BasePermission, IsAuthenticated




from rest_framework.permissions import BasePermission, IsAuthenticated

# Кастомное правило доступа к заявкам
class IsManagerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        # Пускаем только админа и менеджера (контент-менеджер сюда не пройдет)
        return request.user.role in ['admin', 'manager']




class VisitCreateView(APIView):
    def post(self, request):
        ip = request.META.get('REMOTE_ADDR')
        user_agent = request.META.get('HTTP_USER_AGENT')
        Visit.objects.create(ip_address=ip, user_agent=user_agent)
        return Response({"status": "ok"})

# 2. Кастомная аутентификация без CSRF для публичной формы
class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return

# 3. Публичный API для создания заявок с сайта
@method_decorator(csrf_exempt, name='dispatch')     
class LeadCreateView(generics.CreateAPIView):
    queryset = Lead.objects.all()
    serializer_class = LeadSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def perform_create(self, serializer):
        lead = serializer.save()

# 4. API для АДМИНКИ (список заявок, смена статусов, встречи)
class LeadAdminViewSet(viewsets.ModelViewSet):
    queryset = Lead.objects.all().order_by('-created_at')
    serializer_class = LeadAdminSerializer
    permission_classes = [IsManagerOrAdmin]

    @action(detail=True, methods=['post'])
    def set_meeting(self, request, pk=None):
        lead = self.get_object()
        meeting_date = request.data.get('meeting_at') 
        
        if not meeting_date:
            return Response({"error": "Укажите дату и время"}, status=status.HTTP_400_BAD_REQUEST)
            
        lead.meeting_at = meeting_date
        lead.status = 'meeting'
        lead.save()
        
        return Response({"message": "Встреча назначена", "meeting_at": lead.meeting_at})