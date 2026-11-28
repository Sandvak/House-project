import random
from django.core.mail import send_mail
from django.contrib.auth import authenticate, get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from django.conf import settings
from django.middleware.csrf import get_token
from django.http import JsonResponse

User = get_user_model()

# ЭТАП 1: Проверка пароля и отправка кода на почту
class LoginStep1View(APIView):
    def post(self, request):
        username = request.data.get('username', '')
        password = request.data.get('password', '')

        # Проверка по ТЗ (логин только строчными, не менее 6 символов)
        if len(username) < 6 or username != username.lower():
            return Response({"error": "Логин должен быть не менее 6 символов и только строчными буквами"}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)
        
        if user is not None:
            # Генерируем 6-значный код
            code = str(random.randint(100000, 999999))
            user.email_code = code
            user.save()

            # Отправляем код на почту
            if user.email:
                try:
                    send_mail(
                        'Код авторизации в админ-панели',
                        f'Ваш код для входа: {code}',
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        fail_silently=False,
                    )
                    return Response({"message": "Код отправлен на почту", "username": user.username}, status=status.HTTP_200_OK)
                except Exception as e:
                    return Response({"error": f"Ошибка отправки почты: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            else:
                return Response({"error": "У пользователя не указана почта"}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Неверный логин или пароль"}, status=status.HTTP_401_UNAUTHORIZED)


# ЭТАП 2: Проверка кода и выдача токена
class LoginStep2View(APIView):
    def post(self, request):
        username = request.data.get('username', '')
        code = request.data.get('code', '')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "Пользователь не найден"}, status=status.HTTP_404_NOT_FOUND)

        # Проверяем код из поля email_code
        if user.email_code and user.email_code == code:
            # Код верный! Очищаем его (одноразовый) и выдаем токен
            user.email_code = None
            user.save()
            
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "message": "Успешный вход",
                "token": token.key,
                "role": user.role # Отдаем фронтенду роль (admin, manager, content)
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Неверный или устаревший код"}, status=status.HTTP_400_BAD_REQUEST)




# Безопасный эндпоинт для получения CSRF-токена
class GetCsrfTokenView(APIView):
    def get(self, request):
        return JsonResponse({'csrfToken': get_token(request)})