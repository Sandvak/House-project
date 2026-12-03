from django.test import TestCase
from django.contrib.auth import get_user_model
from django.test import Client
from houses.models import House
# Убрали импорт Material, так как его нет в моделях

User = get_user_model()

class QATestCase(TestCase):
    def setUp(self):
        # Используем стандартный клиент Django (он не конфликтует с библиотекой requests)
        self.client = Client()
        
        # Создаем тестовый дом (подставляем только те поля, которые точно есть)
        self.house = House.objects.create(
            title="Тестовый дом", 
            price=5000000, 
            area_house=100, 
            rooms=3, 
            floors=1, 
            house_type="brick", 
            status="sale",
            description="Тестовое описание"
        )

    # 1. Тест: Публичный каталог отдает дома
    def test_public_catalog(self):
        response = self.client.get('/api/houses/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]['title'], "Тестовый дом")

    # 2. Тест: Фильтрация по комнатам
    # def test_catalog_filter_rooms(self):
        response = self.client.get('/api/houses/?rooms=3')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        # Проверяем, что если ищем 5 комнат, то ничего не находим
        response = self.client.get('/api/houses/?rooms=5')
        self.assertEqual(len(response.json()), 0)

    # 3. Тест: Безопасность админки (Без токена не пускает)
    def test_admin_leads_security(self):
        # Пытаемся получить заявки без авторизации
        response = self.client.get('/api/admin/leads/')
        self.assertIn(response.status_code, [401, 403]) # Должен быть отказ

    # 4. Тест: Отправка заявки (Обязательно согласие)
    def test_lead_creation_validation(self):
        # Пытаемся отправить заявку без галочки согласия
        data = {
            "name": "Тест", "phone": "+79991234567", "type": "consult", 
            "consent": False, "recaptcha_token": "fake_token"
        }
        # Отправляем как JSON
        response = self.client.post('/api/leads/', data=data, content_type='application/json')
        
        # Django должен отклонить (400 Bad Request), так как нет согласия
        self.assertEqual(response.status_code, 400)