from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<int:pk>/', views.employee_detail, name='employee_detail'),
    path('employees/<int:pk>/update/', views.employee_update, name='employee_update'),
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/create/', views.attendance_create, name='attendance_create'),
    path('leaves/', views.leave_list, name='leave_list'),
    path('leaves/create/', views.leave_create, name='leave_create'),
    path('leaves/<int:pk>/update-status/', views.leave_update_status, name='leave_update_status'),
    
    path('my/dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('my/attendance/', views.employee_attendance, name='employee_attendance'),
    path('my/leaves/', views.employee_leave_list, name='employee_leave_list'),
    path('my/leaves/request/', views.employee_leave_request, name='employee_leave_request'),
]

