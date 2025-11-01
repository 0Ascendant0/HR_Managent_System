from django.db import models
from employees.models import Employee
from django.core.validators import MinValueValidator


class Salary(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='salary_info')
    base_salary = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=10, default='USD')
    payment_frequency = models.CharField(
        max_length=20,
        choices=[
            ('monthly', 'Monthly'),
            ('bi-weekly', 'Bi-Weekly'),
            ('weekly', 'Weekly'),
        ],
        default='monthly'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.full_name} - {self.base_salary} {self.currency}"


class Allowance(models.Model):
    ALLOWANCE_TYPES = [
        ('housing', 'Housing Allowance'),
        ('transport', 'Transport Allowance'),
        ('medical', 'Medical Allowance'),
        ('meal', 'Meal Allowance'),
        ('bonus', 'Bonus'),
        ('overtime', 'Overtime'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=100)
    allowance_type = models.CharField(max_length=20, choices=ALLOWANCE_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    is_percentage = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.amount}"


class Deduction(models.Model):
    DEDUCTION_TYPES = [
        ('tax', 'Tax'),
        ('insurance', 'Insurance'),
        ('pension', 'Pension'),
        ('loan', 'Loan'),
        ('advance', 'Advance Payment'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=100)
    deduction_type = models.CharField(max_length=20, choices=DEDUCTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    is_percentage = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.amount}"


class Payroll(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='payrolls')
    pay_period_start = models.DateField()
    pay_period_end = models.DateField()
    payment_date = models.DateField()
    
    # Salary components
    base_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    allowances_total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    deductions_total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    overtime_pay = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Calculations
    gross_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Additional info
    days_worked = models.IntegerField(default=0)
    days_absent = models.IntegerField(default=0)
    hours_worked = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    overtime_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    
    # Status and remarks
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    remarks = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_payrolls'
    )

    class Meta:
        ordering = ['-pay_period_start', '-created_at']
        unique_together = ['employee', 'pay_period_start', 'pay_period_end']

    def __str__(self):
        return f"{self.employee.full_name} - {self.pay_period_start} to {self.pay_period_end}"

    def calculate_net_salary(self):
        self.net_salary = self.gross_salary - self.deductions_total
        return self.net_salary

    def calculate_gross_salary(self):
        self.gross_salary = self.base_salary + self.allowances_total + self.overtime_pay
        return self.gross_salary


class PayrollAllowance(models.Model):
    payroll = models.ForeignKey(Payroll, on_delete=models.CASCADE, related_name='payroll_allowances')
    allowance = models.ForeignKey(Allowance, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.payroll.employee.full_name} - {self.allowance.name}"


class PayrollDeduction(models.Model):
    payroll = models.ForeignKey(Payroll, on_delete=models.CASCADE, related_name='payroll_deductions')
    deduction = models.ForeignKey(Deduction, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.payroll.employee.full_name} - {self.deduction.name}"

