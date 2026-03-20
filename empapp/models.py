from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.timezone import now

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('employee', 'Employee'),
    )
    role = models.CharField(
    max_length=20,
    choices=ROLE_CHOICES,
    default="employee"
)
    phone = models.CharField(max_length=15, blank=True, null=True)
    is_first_login = models.BooleanField(default=True) 

    def __str__(self):
        return self.username


class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_name = models.CharField(max_length=100, default="Unknown")
    emp_code = models.CharField(max_length=10, unique=True, blank=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    joining_date = models.DateField()
    place = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.emp_code:
            last = Employee.objects.order_by('id').last()
            new_id = int(last.emp_code[3:]) + 1 if last else 1
            self.emp_code = f"EMP{new_id:03d}"
        super().save(*args, **kwargs)


class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    check_in = models.TimeField()
    check_out = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default="Present")


class Leave(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    leave_type = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        default="Pending"
    )  # ✅ IMPORTANT


class DailyUpdate(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    project_name = models.CharField(max_length=200)
    task_description = models.TextField()
    total_hours = models.FloatField()
    date = models.DateField()


class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    login_time = models.DateTimeField(default=now)