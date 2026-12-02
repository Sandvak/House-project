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
from django.utils import timezone
from datetime import timedelta
from houses.models import House
from .models import Visit
import csv
from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView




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




class DashboardStatsView(APIView):
    from rest_framework.permissions import IsAuthenticated
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        return Response({
            "total_houses": House.objects.count(),
            "total_leads": Lead.objects.count(),
            "visits_day": Visit.objects.filter(created_at__gte=now - timedelta(days=1)).count(),
            "visits_week": Visit.objects.filter(created_at__gte=now - timedelta(days=7)).count(),
            "visits_month": Visit.objects.filter(created_at__gte=now - timedelta(days=30)).count()
        })



class ExportLeadsCSVView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Создаем HTTP-ответ с правильным заголовком для скачивания файла
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="leads_export.csv"'

        # Создаем писатель CSV
        writer = csv.writer(response, delimiter=';') # Точка с запятой, чтобы Excel правильно открыл русские буквы

        # Пишем заголовки таблицы
        writer.writerow(['ID', 'Дата', 'Имя', 'Телефон', 'Email', 'Тип', 'Статус', 'Комментарий', 'Дата встречи'])

        # Берем все заявки из базы
        leads = Lead.objects.all().order_by('-created_at')

        for lead in leads:
            # Переводим статусы и типы на русский для Excel
            status_ru = dict(Lead.STATUS_CHOICES).get(lead.status, lead.status)
            type_ru = dict(Lead.TYPE_CHOICES).get(lead.type, lead.type)
            
            # Форматируем даты
            created = lead.created_at.strftime('%d.%m.%Y %H:%M') if lead.created_at else ''
            meeting = lead.meeting_at.strftime('%d.%m.%Y %H:%M') if lead.meeting_at else ''

            writer.writerow([
                lead.id,
                created,
                lead.name,
                lead.phone,
                lead.email or '',
                type_ru,
                status_ru,
                lead.comment or '',
                meeting
            ])

        return response