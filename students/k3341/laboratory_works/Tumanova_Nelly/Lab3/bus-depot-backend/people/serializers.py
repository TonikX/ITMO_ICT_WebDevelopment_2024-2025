from rest_framework import serializers
from .models import Person, DriverClass, Driver, DriverDowntime


class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = ['id', 'first_name', 'last_name', 'patronymic', 'birth_date']


class DriverClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverClass
        fields = '__all__'


class DriverSerializer(serializers.ModelSerializer):
    salary = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    person_birth_date = serializers.DateField(source='person.birth_date', read_only=True)
    experience_years = serializers.SerializerMethodField()
    person_full_name = serializers.SerializerMethodField()
    class_name = serializers.CharField(source='driver_class.class_name', read_only=True)
    person_id = serializers.IntegerField(source='person.id', read_only=True)
    is_downtime = serializers.BooleanField(read_only=True, default=False)

    class Meta:
        model = Driver
        fields = '__all__'

    def _on_date(self):
        return self.context.get('on_date')

    @staticmethod
    def get_person_full_name(obj):
        return str(obj.person)

    def get_experience_years(self, obj):
        return obj.experience_years_on(self._on_date())

    def get_age(self, obj):
        return obj.age_on(self._on_date())

    def get_salary(self, obj):
        exp = obj.experience_years_on(self._on_date())
        return obj.driver_class.base_salary + exp * obj.EXPERIENCE_BONUS


class DriverDowntimeSerializer(serializers.ModelSerializer):
    driver_name = serializers.SerializerMethodField()

    class Meta:
        model = DriverDowntime
        fields = '__all__'

    @staticmethod
    def get_driver_name(obj):
        return str(obj.driver)