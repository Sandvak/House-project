from rest_framework import serializers
from .models import House, HousePhoto

class HousePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = HousePhoto
        fields = '__all__'

class HouseSerializer(serializers.ModelSerializer):
    # Поля-заглушки для вывода на фронтенд
    area = serializers.FloatField(source='area_house', required=False)
    plot = serializers.FloatField(source='area_land', required=False)
    material = serializers.CharField(source='house_type', required=False)
    status = serializers.CharField(source='get_status_display', read_only=True)
    
    district = serializers.SerializerMethodField()
    popularity = serializers.IntegerField(default=1, required=False)
    image = serializers.SerializerMethodField()
    gallery = serializers.SerializerMethodField()
    plan = serializers.SerializerMethodField()
    house_type_display = serializers.CharField(source='get_house_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = House
        fields = '__all__'

    def create(self, validated_data):
        # Вырезаем виртуальные поля, чтобы Django не падал
        validated_data.pop('get_house_type_display', None)
        validated_data.pop('get_status_display', None)
        validated_data.pop('popularity', None)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.pop('get_house_type_display', None)
        validated_data.pop('get_status_display', None)
        validated_data.pop('popularity', None)
        return super().update(instance, validated_data)

    def get_district(self, obj):
        return "Республика Татарстан"

    def get_image(self, obj):
        request = self.context.get('request')
        main_photo = obj.photos.filter(is_main=True).first() or obj.photos.first()
        if main_photo and request:
            return request.build_absolute_uri(main_photo.image.url)
        return ""

    def get_gallery(self, obj):
        request = self.context.get('request')
        if request:
            return [request.build_absolute_uri(photo.image.url) for photo in obj.photos.all()]
        return []

    def get_plan(self, obj):
        return ""