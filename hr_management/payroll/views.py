from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.template.loader import render_to_string
from employees.models import Employee, Attendance
from .models import Payroll, Salary, Allowance, Deduction, PayrollAllowance, PayrollDeduction
from datetime import date, datetime, timedelta
from decimal import Decimal
import calendar

def staff_required(view_func):
    return login_required(user_passes_test(lambda u: u.is_staff)(view_func))


@staff_required
def payroll_list(request):
    payrolls = Payroll.objects.all().order_by('-pay_period_start', '-created_at')
    
    # Search and filters
    search_query = request.GET.get('search', '')
    if search_query:
        payrolls = payrolls.filter(
            Q(employee__first_name__icontains=search_query) |
            Q(employee__last_name__icontains=search_query) |
            Q(employee__employee_id__icontains=search_query)
        )
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        payrolls = payrolls.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(payrolls, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'payroll/payroll_list.html', context)


@staff_required
def payroll_detail(request, pk):
    payroll = get_object_or_404(Payroll, pk=pk)
    allowances = PayrollAllowance.objects.filter(payroll=payroll)
    deductions = PayrollDeduction.objects.filter(payroll=payroll)
    
    context = {
        'payroll': payroll,
        'allowances': allowances,
        'deductions': deductions,
    }
    return render(request, 'payroll/payroll_detail.html', context)


def _process_single_payroll(employee, pay_period_start, pay_period_end, payment_date, processed_by):
    days_in_period = (pay_period_end - pay_period_start).days + 1
    
    attendances = Attendance.objects.filter(
        employee=employee,
        date__gte=pay_period_start,
        date__lte=pay_period_end
    )
    
    days_worked = attendances.filter(status='present').count()
    days_absent = attendances.filter(status='absent').count()
    hours_worked_sum = attendances.aggregate(Sum('hours_worked'))['hours_worked__sum'] or 0
    overtime_hours_sum = attendances.aggregate(Sum('overtime_hours'))['overtime_hours__sum'] or 0
    hours_worked = Decimal(str(hours_worked_sum)) if hours_worked_sum else Decimal('0')
    overtime_hours = Decimal(str(overtime_hours_sum)) if overtime_hours_sum else Decimal('0')
    
    try:
        salary_info = employee.salary_info
        base_salary = salary_info.base_salary
    except:
        base_salary = Decimal(str(employee.salary)) if employee.salary else Decimal('0')
    
    if not isinstance(base_salary, Decimal):
        base_salary = Decimal(str(base_salary))
    
    if days_worked < days_in_period:
        base_salary = (base_salary / Decimal(days_in_period)) * Decimal(days_worked)
    
    hourly_rate = base_salary / Decimal(days_in_period * 8)
    overtime_hours_decimal = Decimal(str(overtime_hours)) if overtime_hours else Decimal('0')
    overtime_pay = overtime_hours_decimal * hourly_rate * Decimal('1.5')
    
    allowances_total = Decimal('0')
    
    deductions_total = Decimal('0')
    tax_rate = Decimal('0.10')
    gross_before_tax = base_salary + overtime_pay + allowances_total
    tax_deduction = gross_before_tax * tax_rate
    deductions_total = tax_deduction
    
    gross_salary = base_salary + allowances_total + overtime_pay
    net_salary = gross_salary - deductions_total
    payroll = Payroll.objects.create(
        employee=employee,
        pay_period_start=pay_period_start,
        pay_period_end=pay_period_end,
        payment_date=payment_date,
        base_salary=base_salary,
        allowances_total=allowances_total,
        deductions_total=deductions_total,
        overtime_pay=overtime_pay,
        gross_salary=gross_salary,
        net_salary=net_salary,
        days_worked=days_worked,
        days_absent=days_absent,
        hours_worked=hours_worked,
        overtime_hours=overtime_hours,
        status='processed',
        processed_by=processed_by,
    )
    return payroll


@staff_required
def payroll_process(request):
    if request.method == 'POST':
        process_all = request.POST.get('process_all') == 'on'
        
        pay_period_start = datetime.strptime(request.POST.get('pay_period_start'), '%Y-%m-%d').date()
        pay_period_end = datetime.strptime(request.POST.get('pay_period_end'), '%Y-%m-%d').date()
        payment_date = datetime.strptime(request.POST.get('payment_date'), '%Y-%m-%d').date()
        
        if process_all:
            employees = Employee.objects.filter(employment_status='active')
            processed_count = 0
            errors = []
            
            for employee in employees:
                try:
                    if Payroll.objects.filter(
                        employee=employee,
                        pay_period_start=pay_period_start,
                        pay_period_end=pay_period_end
                    ).exists():
                        continue
                    
                    _process_single_payroll(employee, pay_period_start, pay_period_end, payment_date, request.user)
                    processed_count += 1
                except Exception as e:
                    errors.append(f"{employee.full_name}: {str(e)}")
            
            if processed_count > 0:
                messages.success(request, f'Payroll processed successfully for {processed_count} employee(s)!')
            if errors:
                messages.warning(request, f'Some errors occurred: {"; ".join(errors[:5])}')
            
            return redirect('payroll:payroll_list')
        else:
            try:
                employee_id = request.POST.get('employee')
                employee = get_object_or_404(Employee, pk=employee_id)
                
                payroll = _process_single_payroll(employee, pay_period_start, pay_period_end, payment_date, request.user)
                
                messages.success(request, 'Payroll processed successfully!')
                return redirect('payroll:payroll_detail', pk=payroll.pk)
            except Exception as e:
                messages.error(request, f'Error processing payroll: {str(e)}')
    
    employees = Employee.objects.filter(employment_status='active')
    
    today = date.today()
    first_day = date(today.year, today.month, 1)
    last_day = date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
    
    context = {
        'employees': employees,
        'pay_period_start': first_day.isoformat(),
        'pay_period_end': last_day.isoformat(),
        'payment_date': today.isoformat(),
    }
    return render(request, 'payroll/payroll_process.html', context)


@staff_required
def payroll_payslip(request, pk):
    payroll = get_object_or_404(Payroll, pk=pk)
    allowances = PayrollAllowance.objects.filter(payroll=payroll)
    deductions = PayrollDeduction.objects.filter(payroll=payroll)
    
    context = {
        'payroll': payroll,
        'allowances': allowances,
        'deductions': deductions,
    }
    return render(request, 'payroll/payslip.html', context)


@staff_required
def payroll_reports(request):
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    status_filter = request.GET.get('status', '')
    
    payrolls = Payroll.objects.all()
    
    if start_date:
        payrolls = payrolls.filter(pay_period_start__gte=start_date)
    if end_date:
        payrolls = payrolls.filter(pay_period_end__lte=end_date)
    if status_filter:
        payrolls = payrolls.filter(status=status_filter)
    
    total_payrolls = payrolls.count()
    total_gross = payrolls.aggregate(Sum('gross_salary'))['gross_salary__sum'] or 0
    total_deductions = payrolls.aggregate(Sum('deductions_total'))['deductions_total__sum'] or 0
    total_net = payrolls.aggregate(Sum('net_salary'))['net_salary__sum'] or 0
    
    employee_stats = payrolls.values('employee__first_name', 'employee__last_name', 'employee__employee_id').annotate(
        count=Count('id'),
        total_gross=Sum('gross_salary'),
        total_net=Sum('net_salary')
    ).order_by('employee__first_name')
    
    context = {
        'payrolls': payrolls[:100],
        'total_payrolls': total_payrolls,
        'total_gross': total_gross,
        'total_deductions': total_deductions,
        'total_net': total_net,
        'employee_stats': employee_stats,
        'start_date': start_date,
        'end_date': end_date,
        'status_filter': status_filter,
    }
    return render(request, 'payroll/payroll_reports.html', context)


@staff_required
def salary_list(request):
    salaries = Salary.objects.all().order_by('employee__first_name')
    
    search_query = request.GET.get('search', '')
    if search_query:
        salaries = salaries.filter(
            Q(employee__first_name__icontains=search_query) |
            Q(employee__last_name__icontains=search_query) |
            Q(employee__employee_id__icontains=search_query)
        )
    
    context = {
        'salaries': salaries,
        'search_query': search_query,
    }
    return render(request, 'payroll/salary_list.html', context)


@staff_required
def salary_create(request):
    if request.method == 'POST':
        try:
            employee_id = request.POST.get('employee')
            employee = get_object_or_404(Employee, pk=employee_id)
            
            salary = Salary.objects.create(
                employee=employee,
                base_salary=request.POST.get('base_salary'),
                currency=request.POST.get('currency', 'USD'),
                payment_frequency=request.POST.get('payment_frequency', 'monthly'),
            )
            
            employee.salary = salary.base_salary
            employee.save()
            
            messages.success(request, 'Salary information saved successfully!')
            return redirect('salary_list')
        except Exception as e:
            messages.error(request, f'Error saving salary: {str(e)}')
    
    employees = Employee.objects.filter(employment_status='active')
    employees_with_salary = Salary.objects.values_list('employee_id', flat=True)
    employees = employees.exclude(id__in=employees_with_salary)
    context = {
        'employees': employees,
    }
    return render(request, 'payroll/salary_form.html', context)

