from rest_framework import serializers
from .models import User, Employee, Attendance, Leave, DailyUpdate


# -----------------------
# USER SERIALIZER
# -----------------------
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password']
        extra_kwargs = {
            'username': {'validators': []},   # 🔥 REMOVE UNIQUE VALIDATION
        }
# -----------------------
# EMPLOYEE SERIALIZER
# -----------------------
class EmployeeSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = Employee
        fields = '__all__'

    def create(self, validated_data):
        user_data = validated_data.pop('user')

        password = user_data['password']

        user = User(
            username=user_data.get('username'),
            email=user_data.get('email'),
            role=user_data.get('role')
        )

        user.set_password(password)
        user.save()

        employee = Employee.objects.create(user=user, **validated_data)
        return employee

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', None)

        # ✅ Update Employee fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # ✅ Update User manually (NO VALIDATION ISSUE)
        if user_data:
            user = instance.user

            if 'username' in user_data:
                user.username = user_data['username']

            if 'email' in user_data:
                user.email = user_data['email']

            if 'role' in user_data:
                user.role = user_data['role']

            password = user_data.get('password')
            if password and password.strip() != "":
                user.set_password(password)

            user.save()

        return instance
# -----------------------
# OTHER SERIALIZERS
# -----------------------
class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.username', read_only=True)
    employee_code = serializers.CharField(source='employee.emp_code', read_only=True)

    class Meta:
        model = Attendance
        fields = '__all__'


class LeaveSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.username', read_only=True)
    employee_code = serializers.CharField(source='employee.emp_code', read_only=True)

    class Meta:
        model = Leave
        fields = '__all__'


class DailyUpdateSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.username', read_only=True)
    employee_code = serializers.CharField(source='employee.emp_code', read_only=True)

    class Meta:
        model = DailyUpdate
        fields = '__all__'