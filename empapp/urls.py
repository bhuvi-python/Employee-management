from django.urls import path
from .views import *

urlpatterns = [
    path('login/', login_view),

    path('employees/', employee_list),
    path('add-employee/', add_employee),
    path('delete-employee/<int:id>/', delete_employee),
    path('update-employee/<int:id>/', update_employee),

    path('mark-attendance/', mark_attendance),
    path('all-attendance/', all_attendance),
    path('my-attendance/', my_attendance),

    path('apply-leave/', apply_leave),
    path('leave/', get_leaves),
    path('update-leave/<int:id>/', update_leave),  # ✅ IMPORTANT

    path('add-update/', add_update),
    path('all-updates/', all_updates),
]