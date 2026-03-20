from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import check_password
from .models import *
from .serializers import *
from datetime import date
from datetime import datetime
from django.utils.timezone import now

#Login

@api_view(['POST'])
def login_view(request):

    username = request.data.get("username")
    password = request.data.get("password")

    user = User.objects.filter(username=username).first()

    if user and user.check_password(password):

        refresh = RefreshToken.for_user(user)

        return Response({
            "access_token": str(refresh.access_token),
            "role": user.role,
            "username": user.username
        })

    return Response({"error": "Invalid credentials"}, status=401)


# DELETE
@api_view(['DELETE'])
def delete_employee(request, id):
    emp = get_object_or_404(Employee, id=id)
    emp.delete()
    return Response({"msg": "Deleted"})


# ADD EMPLOYEE
@api_view(['POST'])
def add_employee(request):

    user_data = request.data.get("user")

    user = User.objects.create_user(
        username=user_data.get("username"),
        email=user_data.get("email"),
        password=user_data.get("password"),
        role="employee"
    )

    employee = Employee.objects.create(
        user=user,
        employee_name=request.data.get("employee_name"), 
        department=request.data.get("department"),
        designation=request.data.get("designation"),
        salary=request.data.get("salary"),
        joining_date=request.data.get("joining_date")
    )

    return Response({"message": "Employee created"})

# UPDATE
 
@api_view(['PUT'])
def update_employee(request, id):
    try:
        employee = Employee.objects.get(id=id)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)

    serializer = EmployeeSerializer(employee, data=request.data, partial=True)

    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Employee updated successfully", "data": serializer.data})
    
    return Response(serializer.errors, status=400)

# EMPLOYEE ATTENDANCE
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_attendance(request):

    emp = Employee.objects.filter(user=request.user).first()

    print("USER:", request.user)
    print("EMP:", emp)

    if not emp:
        return Response({"error": "Employee not found"}, status=400)

    try:
        attendance = Attendance.objects.create(
            employee=emp,
            date=date.today(),
            check_in=datetime.now().time(),
            status="Present"
        )

        print("✅ SAVED:", attendance)

        return Response({"msg": "Attendance marked successfully"})

    except Exception as e:
        print("❌ ERROR:", str(e))
        return Response({"error": str(e)}, status=400)

# ADMIN VIEW ATTENDANCE
@api_view(['GET'])
def all_attendance(request):
    data = Attendance.objects.all()
    return Response(AttendanceSerializer(data, many=True).data)


# APPLY LEAVE
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_leave(request):

    print("DATA RECEIVED:", request.data)  # 🔥 debug

    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return Response({"error": "Employee not linked"}, status=400)

    # 🔥 CREATE OBJECT MANUALLY (BEST FIX)
    leave = Leave.objects.create(
        employee=emp,
        leave_type=request.data.get("leave_type"),
        start_date=request.data.get("start_date"),
        end_date=request.data.get("end_date"),
        reason=request.data.get("reason"),
        status="Pending"
    )

    print("LEAVE CREATED:", leave.id)  # 🔥 debug

    return Response({"msg": "Leave Applied"})

# ADMIN APPROVE/REJECT
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_leave(request, id):
    leave = Leave.objects.get(id=id)

    print("UPDATING:", leave.id, request.data.get("status"))  # DEBUG

    leave.status = request.data.get("status")
    leave.save()

    return Response({"msg": "Updated"})

# DAILY UPDATE
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_update(request):

    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return Response({"error": "Employee not found"}, status=400)

    try:
        update = DailyUpdate.objects.create(
            employee=emp,
            project_name=request.data.get("project_name"),
            task_description=request.data.get("task_description"),
            total_hours=request.data.get("total_hours"),
            date=now().date()
        )

        print("✅ UPDATE SAVED:", update)

        return Response({"msg": "Update added successfully"})

    except Exception as e:
        print("❌ ERROR:", str(e))
        return Response({"error": str(e)}, status=400)

@api_view(['GET'])
def employee_list(request):
    employees = Employee.objects.all()
    serializer = EmployeeSerializer(employees, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def leave_list(request):

    if request.user.role == "admin":
        leaves = Leave.objects.all()
    else:
        emp = Employee.objects.filter(user=request.user).first()
        leaves = Leave.objects.filter(employee=emp)

    return Response(LeaveSerializer(leaves, many=True).data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def all_updates(request):

    if request.user.role == "admin":
        updates = DailyUpdate.objects.all()
    else:
        emp = Employee.objects.filter(user=request.user).first()
        updates = DailyUpdate.objects.filter(employee=emp)

    return Response(DailyUpdateSerializer(updates, many=True).data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_leaves(request):

    print("FETCH USER:", request.user.username)  # 🔥 debug

    if request.user.role == "admin":
        leaves = Leave.objects.all().order_by('-id')
    else:
        emp = Employee.objects.filter(user=request.user).first()
        print("EMP:", emp)  # 🔥 debug

        if not emp:
            return Response([], status=200)  # ✅ avoid crash

        leaves = Leave.objects.filter(employee=emp).order_by('-id')

    serializer = LeaveSerializer(leaves, many=True)
    print("LEAVES DATA:", serializer.data)  # 🔥 debug

    return Response(serializer.data)

 


# ✅ OUTSIDE (TOP LEVEL FUNCTION)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_attendance(request):

    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return Response([])

    attendance = Attendance.objects.filter(employee=emp).order_by('-id')

    return Response(AttendanceSerializer(attendance, many=True).data)