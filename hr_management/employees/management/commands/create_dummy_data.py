from django.core.management.base import BaseCommand
from django.utils import timezone
from employees.models import Department, Position, Employee, Attendance, Leave
from payroll.models import Salary, Allowance, Deduction, Payroll, PayrollAllowance, PayrollDeduction
from django.contrib.auth.models import User
from datetime import date, timedelta
import random

class Command(BaseCommand):
    help = 'Creates dummy data for all database tables'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating dummy data...'))
        
        self.stdout.write('Clearing existing data...')
        PayrollDeduction.objects.all().delete()
        PayrollAllowance.objects.all().delete()
        Payroll.objects.all().delete()
        Leave.objects.all().delete()
        Attendance.objects.all().delete()
        Salary.objects.all().delete()
        Employee.objects.all().delete()
        Position.objects.all().delete()
        Department.objects.all().delete()
        Allowance.objects.all().delete()
        Deduction.objects.all().delete()
        
        self.stdout.write('Creating departments...')
        departments_data = [
            {'name': 'Human Resources', 'description': 'HR Department'},
            {'name': 'Information Technology', 'description': 'IT Department'},
            {'name': 'Finance', 'description': 'Finance Department'},
            {'name': 'Marketing', 'description': 'Marketing Department'},
            {'name': 'Sales', 'description': 'Sales Department'},
            {'name': 'Operations', 'description': 'Operations Department'},
        ]
        departments = []
        for dept_data in departments_data:
            dept, created = Department.objects.get_or_create(name=dept_data['name'], defaults=dept_data)
            departments.append(dept)
        
        self.stdout.write('Creating positions...')
        positions = []
        position_titles = {
            'Human Resources': ['HR Manager', 'HR Specialist', 'Recruiter'],
            'Information Technology': ['IT Manager', 'Software Developer', 'System Administrator', 'Network Engineer'],
            'Finance': ['Finance Manager', 'Accountant', 'Financial Analyst'],
            'Marketing': ['Marketing Manager', 'Marketing Specialist', 'Content Creator'],
            'Sales': ['Sales Manager', 'Sales Representative', 'Account Executive'],
            'Operations': ['Operations Manager', 'Operations Coordinator'],
        }
        
        for dept in departments:
            for title in position_titles.get(dept.name, []):
                pos, created = Position.objects.get_or_create(
                    title=title,
                    department=dept,
                    defaults={'description': f'{title} position in {dept.name}'}
                )
                positions.append(pos)
        
        self.stdout.write('Creating employees...')
        first_names = ['John', 'Jane', 'Michael', 'Emily', 'David', 'Sarah', 'Robert', 'Jessica', 
                      'William', 'Amanda', 'James', 'Ashley', 'Daniel', 'Melissa', 'Matthew', 'Nicole',
                      'Christopher', 'Stephanie', 'Anthony', 'Michelle', 'Mark', 'Kimberly', 'Donald', 'Amy']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
                     'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Wilson', 'Anderson', 'Thomas', 'Taylor']
        
        employees = []
        for i in range(30):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            employee_id = f'EMP{str(i+1).zfill(4)}'
            email = f'{first_name.lower()}.{last_name.lower()}{i+1}@company.com'
            
            dept = random.choice(departments)
            dept_positions = Position.objects.filter(department=dept)
            position = random.choice(list(dept_positions)) if dept_positions.exists() else None
            
            employee = Employee.objects.create(
                employee_id=employee_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=f'+1-555-{random.randint(100,999)}-{random.randint(1000,9999)}',
                address=f'{random.randint(100,9999)} Main St, City, State {random.randint(10000,99999)}',
                date_of_birth=date(1990, 1, 1) - timedelta(days=random.randint(18*365, 50*365)),
                date_joined=date.today() - timedelta(days=random.randint(30, 1825)),
                department=dept,
                position=position,
                employment_status=random.choice(['active', 'active', 'active', 'inactive', 'terminated']),
                salary=random.randint(35000, 120000)
            )
            employees.append(employee)
        
        self.stdout.write('Creating salary records...')
        active_employees = [e for e in employees if e.employment_status == 'active']
        for employee in active_employees:
            Salary.objects.create(
                employee=employee,
                base_salary=employee.salary,
                currency='USD',
                payment_frequency=random.choice(['monthly', 'bi-weekly'])
            )
        
        self.stdout.write('Creating allowances...')
        allowances_data = [
            {'name': 'Housing Allowance', 'allowance_type': 'housing', 'amount': 500, 'is_percentage': False},
            {'name': 'Transport Allowance', 'allowance_type': 'transport', 'amount': 200, 'is_percentage': False},
            {'name': 'Medical Allowance', 'allowance_type': 'medical', 'amount': 300, 'is_percentage': False},
            {'name': 'Meal Allowance', 'allowance_type': 'meal', 'amount': 150, 'is_percentage': False},
            {'name': 'Performance Bonus', 'allowance_type': 'bonus', 'amount': 1000, 'is_percentage': False},
            {'name': 'Overtime Pay', 'allowance_type': 'overtime', 'amount': 25, 'is_percentage': False},
        ]
        allowances = []
        for allow_data in allowances_data:
            allow, created = Allowance.objects.get_or_create(name=allow_data['name'], defaults=allow_data)
            allowances.append(allow)
        
        self.stdout.write('Creating deductions...')
        deductions_data = [
            {'name': 'Federal Tax', 'deduction_type': 'tax', 'amount': 15, 'is_percentage': True},
            {'name': 'State Tax', 'deduction_type': 'tax', 'amount': 5, 'is_percentage': True},
            {'name': 'Health Insurance', 'deduction_type': 'insurance', 'amount': 200, 'is_percentage': False},
            {'name': 'Retirement Plan', 'deduction_type': 'pension', 'amount': 10, 'is_percentage': True},
            {'name': 'Social Security', 'deduction_type': 'tax', 'amount': 6.2, 'is_percentage': True},
        ]
        deductions = []
        for ded_data in deductions_data:
            ded, created = Deduction.objects.get_or_create(name=ded_data['name'], defaults=ded_data)
            deductions.append(ded)
        
        self.stdout.write('Creating attendance records...')
        for employee in active_employees[:20]:
            for i in range(30):
                att_date = date.today() - timedelta(days=i)
                if att_date.weekday() < 5:
                    status = random.choices(
                        ['present', 'absent', 'late', 'half_day'],
                        weights=[70, 10, 15, 5]
                    )[0]
                    
                    check_in = None
                    check_out = None
                    hours_worked = 0
                    
                    if status in ['present', 'late', 'half_day']:
                        check_in_hour = random.randint(8, 10) if status == 'late' else random.randint(8, 9)
                        check_in = timezone.now().replace(hour=check_in_hour, minute=random.randint(0, 59), second=0, microsecond=0).time()
                        check_out_hour = random.randint(17, 19)
                        check_out = timezone.now().replace(hour=check_out_hour, minute=random.randint(0, 59), second=0, microsecond=0).time()
                        
                        if status == 'half_day':
                            hours_worked = 4.0
                        else:
                            hours_worked = 8.0 + random.uniform(-0.5, 1.0)
                    
                    Attendance.objects.create(
                        employee=employee,
                        date=att_date,
                        check_in=check_in,
                        check_out=check_out,
                        status=status,
                        hours_worked=hours_worked,
                        overtime_hours=random.uniform(0, 2) if status == 'present' else 0,
                        remarks=''
                    )
        
        self.stdout.write('Creating leave records...')
        leave_types = ['annual', 'sick', 'personal', 'maternity', 'paternity', 'unpaid']
        for employee in active_employees:
            num_leaves = random.randint(1, 3)
            for _ in range(num_leaves):
                start_date = date.today() - timedelta(days=random.randint(0, 180))
                days = random.randint(1, 10)
                end_date = start_date + timedelta(days=days)
                
                if end_date <= date.today():
                    status = random.choice(['approved', 'approved', 'rejected', 'pending'])
                else:
                    status = random.choice(['pending', 'pending', 'approved'])
                
                Leave.objects.create(
                    employee=employee,
                    leave_type=random.choice(leave_types),
                    start_date=start_date,
                    end_date=end_date,
                    days_requested=days,
                    reason=random.choice([
                        'Family emergency',
                        'Medical appointment',
                        'Vacation',
                        'Personal reasons',
                        'Health issues'
                    ]),
                    status=status,
                    remarks=''
                    )
        
        self.stdout.write('Creating payroll records...')
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            admin_user = User.objects.create_user('admin', 'admin@company.com', 'admin123', is_staff=True, is_superuser=True)
        
        for employee in active_employees[:15]:
            try:
                salary_obj = Salary.objects.get(employee=employee)
                base_salary = salary_obj.base_salary
                
                for month_offset in range(3):
                    period_start = date.today().replace(day=1) - timedelta(days=30 * month_offset)
                    period_end = period_start + timedelta(days=29)
                    payment_date = period_start + timedelta(days=15)
                    
                    attendances = Attendance.objects.filter(
                        employee=employee,
                        date__gte=period_start,
                        date__lte=period_end
                    )
                    days_worked = attendances.filter(status='present').count()
                    days_absent = attendances.filter(status='absent').count()
                    hours_worked = sum([a.hours_worked for a in attendances])
                    overtime_hours = sum([a.overtime_hours for a in attendances])
                    
                    allowances_total = 0
                    selected_allowances = random.sample(allowances, k=random.randint(2, 4))
                    for allow in selected_allowances:
                        if allow.is_percentage:
                            amount = (base_salary * allow.amount) / 100
                        else:
                            amount = allow.amount
                        allowances_total += amount
                    
                    deductions_total = 0
                    selected_deductions = random.sample(deductions, k=random.randint(2, 4))
                    for ded in selected_deductions:
                        if ded.is_percentage:
                            amount = (base_salary * ded.amount) / 100
                        else:
                            amount = ded.amount
                        deductions_total += amount
                    
                    overtime_pay = overtime_hours * 25
                    gross_salary = base_salary + allowances_total + overtime_pay
                    net_salary = gross_salary - deductions_total
                    
                    payroll = Payroll.objects.create(
                        employee=employee,
                        pay_period_start=period_start,
                        pay_period_end=period_end,
                        payment_date=payment_date,
                        base_salary=base_salary,
                        allowances_total=allowances_total,
                        deductions_total=deductions_total,
                        overtime_pay=overtime_pay,
                        gross_salary=gross_salary,
                        net_salary=net_salary,
                        days_worked=days_worked,
                        days_absent=days_absent,
                        hours_worked=float(hours_worked),
                        overtime_hours=float(overtime_hours),
                        status=random.choice(['paid', 'processed', 'pending']),
                        processed_by=admin_user
                    )
                    
                    for allow in selected_allowances:
                        if allow.is_percentage:
                            amount = (base_salary * allow.amount) / 100
                        else:
                            amount = allow.amount
                        PayrollAllowance.objects.create(
                            payroll=payroll,
                            allowance=allow,
                            amount=amount
                        )
                    
                    for ded in selected_deductions:
                        if ded.is_percentage:
                            amount = (base_salary * ded.amount) / 100
                        else:
                            amount = ded.amount
                        PayrollDeduction.objects.create(
                            payroll=payroll,
                            deduction=ded,
                            amount=amount
                        )
            except Salary.DoesNotExist:
                continue
        
        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully created dummy data:'))
        self.stdout.write(f'  - Departments: {Department.objects.count()}')
        self.stdout.write(f'  - Positions: {Position.objects.count()}')
        self.stdout.write(f'  - Employees: {Employee.objects.count()}')
        self.stdout.write(f'  - Salaries: {Salary.objects.count()}')
        self.stdout.write(f'  - Allowances: {Allowance.objects.count()}')
        self.stdout.write(f'  - Deductions: {Deduction.objects.count()}')
        self.stdout.write(f'  - Attendance records: {Attendance.objects.count()}')
        self.stdout.write(f'  - Leave records: {Leave.objects.count()}')
        self.stdout.write(f'  - Payroll records: {Payroll.objects.count()}'))

