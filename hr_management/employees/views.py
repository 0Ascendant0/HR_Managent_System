from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from .models import Employee, Department, Position, Attendance, Leave
from datetime import date, datetime, timedelta

def staff_required(view_func):
    return login_required(user_passes_test(lambda u: u.is_staff)(view_func))


@staff_required
def dashboard(request):
    total_employees = Employee.objects.filter(employment_status='active').count()
    total_departments = Department.objects.count()
    today_attendance = Attendance.objects.filter(date=date.today()).count()
    pending_leaves = Leave.objects.filter(status='pending').count()
    
    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'today_attendance': today_attendance,
        'pending_leaves': pending_leaves,
    }
    return render(request, 'employees/dashboard.html', context)


@staff_required
def employee_list(request):
    employees = Employee.objects.all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        employees = employees.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    dept_filter = request.GET.get('department', '')
    if dept_filter:
        employees = employees.filter(department_id=dept_filter)
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        employees = employees.filter(employment_status=status_filter)
    
    paginator = Paginator(employees, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    departments = Department.objects.all()
    
    context = {
        'page_obj': page_obj,
        'departments': departments,
        'search_query': search_query,
        'dept_filter': dept_filter,
        'status_filter': status_filter,
    }
    return render(request, 'employees/employee_list.html', context)


@staff_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    attendances = Attendance.objects.filter(employee=employee).order_by('-date')[:30]
    leaves = Leave.objects.filter(employee=employee).order_by('-created_at')[:10]
    
    context = {
        'employee': employee,
        'attendances': attendances,
        'leaves': leaves,
    }
    return render(request, 'employees/employee_detail.html', context)


@staff_required
def employee_create(request):
    if request.method == 'POST':
        try:
            department = None
            dept_name = request.POST.get('department', '').strip()
            if dept_name:
                department, _ = Department.objects.get_or_create(name=dept_name, defaults={'description': ''})
            
            position = None
            pos_title = request.POST.get('position', '').strip()
            if pos_title:
                if department:
                    position, _ = Position.objects.get_or_create(
                        title=pos_title,
                        department=department,
                        defaults={'description': ''}
                    )
                else:
                    default_dept = Department.objects.first()
                    if default_dept:
                        position, _ = Position.objects.get_or_create(
                            title=pos_title,
                            department=default_dept,
                            defaults={'description': ''}
                        )
            
            email = request.POST.get('email')
            password = request.POST.get('password') or 'employee123'
            employee_id = request.POST.get('employee_id')
            username = employee_id
            
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
            )
            employee = Employee.objects.create(
                user=user,
                employee_id=request.POST.get('employee_id'),
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                email=email,
                phone=request.POST.get('phone', ''),
                address=request.POST.get('address', ''),
                date_of_birth=request.POST.get('date_of_birth') or None,
                date_joined=request.POST.get('date_joined'),
                department=department,
                position=position,
                employment_status=request.POST.get('employment_status', 'active'),
                salary=request.POST.get('salary', 0),
            )
            messages.success(request, 'Employee created successfully!')
            return redirect('employees:employee_detail', pk=employee.pk)
        except Exception as e:
            messages.error(request, f'Error creating employee: {str(e)}')
    
    context = {}
    return render(request, 'employees/employee_form.html', context)


@staff_required
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        try:
            dept_name = request.POST.get('department', '').strip()
            if dept_name:
                department, _ = Department.objects.get_or_create(name=dept_name, defaults={'description': ''})
            else:
                department = None
            
            pos_title = request.POST.get('position', '').strip()
            if pos_title:
                dept_to_use = department or employee.department
                if dept_to_use:
                    position, _ = Position.objects.get_or_create(
                        title=pos_title,
                        department=dept_to_use,
                        defaults={'description': ''}
                    )
                else:
                    default_dept = Department.objects.first()
                    if default_dept:
                        position, _ = Position.objects.get_or_create(
                            title=pos_title,
                            department=default_dept,
                            defaults={'description': ''}
                        )
                    else:
                        position = None
            else:
                position = None
            
            user = employee.user
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            user.email = request.POST.get('email')
            password = request.POST.get('password', '').strip()
            if password:
                user.set_password(password)
            user.save()
            employee.first_name = request.POST.get('first_name')
            employee.last_name = request.POST.get('last_name')
            employee.email = request.POST.get('email')
            employee.phone = request.POST.get('phone', '')
            employee.address = request.POST.get('address', '')
            employee.date_of_birth = request.POST.get('date_of_birth') or None
            employee.date_joined = request.POST.get('date_joined')
            employee.department = department
            employee.position = position
            employee.employment_status = request.POST.get('employment_status', 'active')
            employee.salary = request.POST.get('salary', 0)
            employee.save()
            
            messages.success(request, 'Employee updated successfully!')
            return redirect('employees:employee_detail', pk=employee.pk)
        except Exception as e:
            messages.error(request, f'Error updating employee: {str(e)}')
    
    context = {
        'employee': employee,
    }
    return render(request, 'employees/employee_form.html', context)


@staff_required
def attendance_list(request):
    attendances = Attendance.objects.all().order_by('-date', '-created_at')
    
    search_query = request.GET.get('search', '')
    if search_query:
        attendances = attendances.filter(
            Q(employee__first_name__icontains=search_query) |
            Q(employee__last_name__icontains=search_query) |
            Q(employee__employee_id__icontains=search_query)
        )
    
    date_filter = request.GET.get('date', '')
    if date_filter:
        attendances = attendances.filter(date=date_filter)
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        attendances = attendances.filter(status=status_filter)
    
    paginator = Paginator(attendances, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'date_filter': date_filter or date.today().isoformat(),
        'status_filter': status_filter,
    }
    return render(request, 'employees/attendance_list.html', context)


@staff_required
def attendance_create(request):
    if request.method == 'POST':
        try:
            employee_id = request.POST.get('employee')
            employee = get_object_or_404(Employee, pk=employee_id)
            
            attendance = Attendance.objects.create(
                employee=employee,
                date=request.POST.get('date'),
                check_in=request.POST.get('check_in') or None,
                check_out=request.POST.get('check_out') or None,
                status=request.POST.get('status', 'present'),
                hours_worked=request.POST.get('hours_worked', 0),
                overtime_hours=request.POST.get('overtime_hours', 0),
                remarks=request.POST.get('remarks', ''),
            )
            messages.success(request, 'Attendance recorded successfully!')
            return redirect('employees:attendance_list')
        except Exception as e:
            messages.error(request, f'Error recording attendance: {str(e)}')
    
    employees = Employee.objects.filter(employment_status='active')
    context = {
        'employees': employees,
        'default_date': date.today().isoformat(),
    }
    return render(request, 'employees/attendance_form.html', context)


@staff_required
def leave_list(request):
    leaves = Leave.objects.all().order_by('-created_at')
    
    search_query = request.GET.get('search', '')
    if search_query:
        leaves = leaves.filter(
            Q(employee__first_name__icontains=search_query) |
            Q(employee__last_name__icontains=search_query) |
            Q(employee__employee_id__icontains=search_query)
        )
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        leaves = leaves.filter(status=status_filter)
    
    leave_type_filter = request.GET.get('leave_type', '')
    if leave_type_filter:
        leaves = leaves.filter(leave_type=leave_type_filter)
    
    paginator = Paginator(leaves, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'leave_type_filter': leave_type_filter,
    }
    return render(request, 'employees/leave_list.html', context)


@staff_required
def leave_create(request):
    if request.method == 'POST':
        try:
            employee_id = request.POST.get('employee')
            employee = get_object_or_404(Employee, pk=employee_id)
            
            start_date = datetime.strptime(request.POST.get('start_date'), '%Y-%m-%d').date()
            end_date = datetime.strptime(request.POST.get('end_date'), '%Y-%m-%d').date()
            days_requested = (end_date - start_date).days + 1
            
            leave = Leave.objects.create(
                employee=employee,
                leave_type=request.POST.get('leave_type'),
                start_date=start_date,
                end_date=end_date,
                days_requested=days_requested,
                reason=request.POST.get('reason'),
                status='pending',
            )
            messages.success(request, 'Leave request submitted successfully!')
            return redirect('employees:leave_list')
        except Exception as e:
            messages.error(request, f'Error submitting leave request: {str(e)}')
    
    employees = Employee.objects.filter(employment_status='active')
    context = {
        'employees': employees,
    }
    return render(request, 'employees/leave_form.html', context)


@staff_required
def leave_update_status(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        leave.status = status
        if status == 'approved':
            leave.approved_by = request.user
            leave.approved_at = datetime.now()
        leave.remarks = request.POST.get('remarks', '')
        leave.save()
        messages.success(request, f'Leave request {status}!')
        return redirect('employees:leave_list')
    
    context = {
        'leave': leave,
    }
    return render(request, 'employees/leave_status_update.html', context)


@login_required
def employee_dashboard(request):
    try:
        employee = request.user.employee_profile
    except Employee.DoesNotExist:
        messages.error(request, 'Employee profile not found.')
        return redirect('login')
    
    total_annual_leave = 20
    approved_leaves = Leave.objects.filter(
        employee=employee,
        leave_type='annual',
        status='approved'
    )
    used_leave_days = sum([leave.days_requested for leave in approved_leaves])
    remaining_leave_days = total_annual_leave - used_leave_days
    
    recent_attendances = Attendance.objects.filter(employee=employee).order_by('-date')[:10]
    
    pending_leaves = Leave.objects.filter(employee=employee, status='pending').order_by('-created_at')
    
    from payroll.models import Payroll
    latest_payroll = Payroll.objects.filter(employee=employee).order_by('-pay_period_start').first()
    
    context = {
        'employee': employee,
        'salary': employee.salary,
        'remaining_leave_days': max(0, remaining_leave_days),
        'used_leave_days': used_leave_days,
        'total_annual_leave': total_annual_leave,
        'recent_attendances': recent_attendances,
        'pending_leaves': pending_leaves,
        'latest_payroll': latest_payroll,
    }
    return render(request, 'employees/employee_dashboard.html', context)


@login_required
def employee_attendance(request):
    try:
        employee = request.user.employee_profile
    except Employee.DoesNotExist:
        messages.error(request, 'Employee profile not found.')
        return redirect('login')
    
    attendances = Attendance.objects.filter(employee=employee).order_by('-date')
    
    date_filter = request.GET.get('date', '')
    if date_filter:
        attendances = attendances.filter(date=date_filter)
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        attendances = attendances.filter(status=status_filter)
    
    paginator = Paginator(attendances, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'employee': employee,
        'date_filter': date_filter or date.today().isoformat(),
        'status_filter': status_filter,
    }
    return render(request, 'employees/employee_attendance.html', context)


@login_required
def employee_leave_list(request):
    try:
        employee = request.user.employee_profile
    except Employee.DoesNotExist:
        messages.error(request, 'Employee profile not found.')
        return redirect('login')
    
    leaves = Leave.objects.filter(employee=employee).order_by('-created_at')
    
    total_annual_leave = 20
    approved_leaves = leaves.filter(leave_type='annual', status='approved')
    used_leave_days = sum([leave.days_requested for leave in approved_leaves])
    remaining_leave_days = max(0, total_annual_leave - used_leave_days)
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        leaves = leaves.filter(status=status_filter)
    
    paginator = Paginator(leaves, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'employee': employee,
        'remaining_leave_days': remaining_leave_days,
        'used_leave_days': used_leave_days,
        'total_annual_leave': total_annual_leave,
        'status_filter': status_filter,
    }
    return render(request, 'employees/employee_leave_list.html', context)


@login_required
def employee_leave_request(request):
    try:
        employee = request.user.employee_profile
    except Employee.DoesNotExist:
        messages.error(request, 'Employee profile not found.')
        return redirect('login')
    
    if request.method == 'POST':
        try:
            start_date = datetime.strptime(request.POST.get('start_date'), '%Y-%m-%d').date()
            end_date = datetime.strptime(request.POST.get('end_date'), '%Y-%m-%d').date()
            days_requested = (end_date - start_date).days + 1
            
            leave = Leave.objects.create(
                employee=employee,
                leave_type=request.POST.get('leave_type'),
                start_date=start_date,
                end_date=end_date,
                days_requested=days_requested,
                reason=request.POST.get('reason'),
                status='pending',
            )
            messages.success(request, 'Leave request submitted successfully!')
            return redirect('employees:employee_leave_list')
        except Exception as e:
            messages.error(request, f'Error submitting leave request: {str(e)}')
    
    context = {
        'employee': employee,
    }
    return render(request, 'employees/employee_leave_request.html', context)

