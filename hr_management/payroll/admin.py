from django.contrib import admin
from .models import Salary, Allowance, Deduction, Payroll

admin.site.register(Salary)
admin.site.register(Allowance)
admin.site.register(Deduction)
admin.site.register(Payroll)

