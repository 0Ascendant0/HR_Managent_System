# HR Management System

A comprehensive Django-based Human Resources and Payroll Management System designed to automate employee data management, attendance tracking, salary computation, and reporting.

## Features

### Admin/Staff Features
- **Employee Management**: Create, view, update, and manage employee records
- **Department & Position Management**: Manage organizational structure with text-based inputs
- **Attendance Management**: Record and track employee attendance logs
- **Leave Management**: Approve or reject employee leave requests
- **Payroll Processing**: Process payroll for individual employees or all active employees
- **Reports & Analytics**: View comprehensive payroll reports and employee statistics
- **Dashboard**: View key HR metrics including total employees, departments, attendance, and pending leaves

### Employee Features
- **Personal Dashboard**: View salary information, leave balance, recent attendance, and pending leave requests
- **Attendance View**: View personal attendance records with filtering options
- **Leave Management**: Request leave and view leave history with remaining leave days
- **Salary Information**: Access latest payroll information

## System Architecture

### Applications
The system consists of two main Django apps:

1. **employees**: Manages employee data, departments, positions, attendance, and leave records
2. **payroll**: Handles salary structures, allowances, deductions, and payroll processing

### Authentication & Authorization
- **Admin/Staff Users**: Can access all administrative features
- **Employee Users**: Can only access their personal dashboard and related information
- **Custom Login Redirect**: Automatically redirects users to appropriate dashboard based on user type

## Username Mechanism for Employees

When an employee is created through the system, a Django User account is automatically created with the following specifications:

### Username Assignment
- **Primary Username**: The employee's `employee_id` is used as the username
- **Uniqueness Handling**: If the employee_id already exists as a username in the system, the system automatically appends a numeric suffix (e.g., `EMP001` becomes `EMP0011`, `EMP0012`, etc.) to ensure uniqueness
- **Default Password**: If no password is provided during employee creation, a default password of `employee123` is assigned
- **User Account Link**: Each Employee record is linked to a User account through a OneToOne relationship, allowing employees to log in to the system

### Login Process
1. Employee enters their **employee_id** as the username
2. Employee enters their password
3. System authenticates and redirects:
   - **Staff users** → Admin Dashboard (`/employees/dashboard/`)
   - **Regular employees** → Employee Dashboard (`/employees/my/dashboard/`)

### Example
- Employee ID: `EMP0001`
- Username: `EMP0001`
- Password: `employee123` (default) or custom password set during creation

## Installation & Setup

### Prerequisites
- Python 3.8+
- Django 5.2+

### Installation Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd hr_management
   ```

2. **Install dependencies** (if using a virtual environment)
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a superuser** (admin account)
   ```bash
   python manage.py createsuperuser
   ```

5. **Populate database with dummy data** (optional)
   ```bash
   python manage.py create_dummy_data
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser and navigate to `http://127.0.0.1:8000`
   - Login page will be displayed automatically

## Usage Guide

### For Administrators

1. **Login**: Use your admin credentials to access the system
2. **Create Employees**: Navigate to Employees → Create Employee
   - Enter employee details including Employee ID
   - System automatically creates a user account with Employee ID as username
3. **Manage Attendance**: Record daily attendance for employees
4. **Process Payroll**: Navigate to Payroll → Process Payroll
   - Choose to process for individual employee or all active employees
5. **Approve Leaves**: Review and approve/reject leave requests from employees

### For Employees

1. **Login**: Use your Employee ID as username and your assigned password
2. **View Dashboard**: Access your personal dashboard showing:
   - Current salary
   - Remaining leave days (out of 20 annual leave days)
   - Recent attendance records
   - Pending leave requests
3. **Request Leave**: Submit leave requests through the leave management section
4. **View Attendance**: Check your personal attendance records with date and status filters

## Database Models

### Employees App
- **Employee**: Employee profile information linked to User account
- **Department**: Organizational departments (text input)
- **Position**: Job positions within departments (text input)
- **Attendance**: Daily attendance records with check-in/check-out times
- **Leave**: Leave requests with approval workflow

### Payroll App
- **Salary**: Base salary information for employees
- **Allowance**: Reusable allowance types (housing, transport, medical, etc.)
- **Deduction**: Reusable deduction types (tax, insurance, pension, etc.)
- **Payroll**: Processed payroll records for pay periods
- **PayrollAllowance**: Many-to-many relationship between Payroll and Allowance
- **PayrollDeduction**: Many-to-many relationship between Payroll and Deduction

## Payroll Calculation Logic

The system calculates payroll based on:
1. **Base Salary**: Employee's base salary (prorated if worked less than full period)
2. **Attendance**: Days worked and hours worked from attendance records
3. **Overtime**: Overtime hours worked × hourly rate × 1.5
4. **Allowances**: Additional allowances (currently set to 0, but structure exists)
5. **Deductions**: Tax deductions (10% of gross salary) and other deductions
6. **Net Salary**: Gross salary minus total deductions

## Design

- **Color Scheme**: Monochromatic white and blue theme (mainly white with different shades of blue)
- **Framework**: Bootstrap 5 for responsive design
- **Icons**: Bootstrap Icons
- **Typography**: Inter font family for modern, clean appearance

## Security Features

- Django's built-in authentication system
- Staff-only decorators for admin views
- CSRF protection on all forms
- Secure logout (POST method required)
- User profile linked to employee records for access control

## File Structure

```
hr_management/
├── employees/
│   ├── models.py          # Employee, Department, Position, Attendance, Leave models
│   ├── views.py           # Employee and attendance management views
│   ├── urls.py            # URL routing for employee app
│   └── templates/         # Employee-related templates
├── payroll/
│   ├── models.py          # Payroll, Salary, Allowance, Deduction models
│   ├── views.py           # Payroll processing and reporting views
│   ├── urls.py            # URL routing for payroll app
│   └── templates/         # Payroll-related templates
├── templates/
│   ├── base.html          # Base template with navigation and styling
│   └── registration/
│       └── login.html     # Login page
└── manage.py              # Django management script
```

## Notes

- Department and Position are entered as text fields (not dropdowns), allowing flexible organizational structures
- Leave balance calculation assumes 20 annual leave days per year
- Default password for new employees is `employee123` if not specified
- Payroll can be processed for individual employees or all active employees at once
- The system prevents duplicate payroll records for the same employee and pay period

## Support

For issues or questions, please contact the system administrator.
