from django.contrib import admin
from .models import User, Employee, Attendance, Leave, DailyUpdate, LoginHistory
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin


# -----------------------------
# USER ADMIN
# -----------------------------
@admin.register(User)
class UserAdmin(BaseUserAdmin):

    # SHOW IN LIST
    list_display = ("username", "email", "role", "phone", "is_staff")

    # SHOW WHEN EDITING USER
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Extra Info", {"fields": ("role", "phone")}),
    )

    # 🔥 SHOW WHEN ADDING USER (IMPORTANT)
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2", "role", "phone"),
        }),
    )

# -----------------------------
# EMPLOYEE ADMIN
# -----------------------------
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('emp_code', 'user', 'department', 'designation', 'salary', 'joining_date')
    search_fields = ('emp_code', 'user__username', 'designation')
    list_filter = ('department', 'designation')
    ordering = ('emp_code',)


# -----------------------------
# ATTENDANCE ADMIN
# -----------------------------
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'check_in', 'check_out', 'status')
    list_filter = ('status', 'date')
    search_fields = ('employee__emp_code',)


# -----------------------------
# LEAVE ADMIN
# -----------------------------
@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'status')
    list_filter = ('status', 'leave_type')
    search_fields = ('employee__emp_code',)


 


# -----------------------------
# DAILY UPDATE ADMIN
# -----------------------------
@admin.register(DailyUpdate)
class DailyUpdateAdmin(admin.ModelAdmin):
    list_display = ('employee', 'project_name', 'date', 'total_hours')
    search_fields = ('employee__emp_code', 'project_name')


# -----------------------------
# LOGIN HISTORY ADMIN
# -----------------------------
@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time')
    search_fields = ('user__username',)

