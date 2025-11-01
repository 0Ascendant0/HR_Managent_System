from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    path('', views.payroll_list, name='payroll_list'),
    path('process/', views.payroll_process, name='payroll_process'),
    path('<int:pk>/', views.payroll_detail, name='payroll_detail'),
    path('<int:pk>/payslip/', views.payroll_payslip, name='payroll_payslip'),
    path('reports/', views.payroll_reports, name='payroll_reports'),
    path('salaries/', views.salary_list, name='salary_list'),
    path('salaries/create/', views.salary_create, name='salary_create'),
]

