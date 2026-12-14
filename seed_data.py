
import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'accesslens.settings')
django.setup()

from core.models import Department, Employee, Permission
from core.models import RolePermission, EmployeePermission, ActivityLog


# Create departments
departments = ['HR', 'Finance', 'Engineering', 'Marketing', 'IT']

for name in departments:
    Department.objects.get_or_create(name=name)

print("Departments created")


# Create permissions
permissions = [
    ('View Employee Records', 'HR', 'High'),
    ('Edit Employee Records', 'HR', 'High'),
    ('View Performance Reviews', 'HR', 'Medium'),

    ('View Salaries', 'Finance', 'High'),
    ('Create Payments', 'Finance', 'High'),
    ('Approve Payments', 'Finance', 'High'),
    ('View Invoices', 'Finance', 'Medium'),

    ('View Source Code', 'Engineering', 'High'),
    ('Edit Source Code', 'Engineering', 'High'),
    ('View Technical Documents', 'Engineering', 'Medium'),

    ('View Campaigns', 'Marketing', 'Low'),
    ('Edit Campaigns', 'Marketing', 'Medium'),
    ('View Customer Records', 'Marketing', 'High'),

    ('Manage Accounts', 'IT', 'High'),
    ('Modify System Settings', 'IT', 'High'),
]

for name, dept, sensitivity in permissions:
    Permission.objects.get_or_create(
        name=name,
        defaults={
            'department': Department.objects.get(name=dept),
            'sensitivity': sensitivity
        }
    )

print("Permissions created")


# Define expected permissions for each role
policies = [
    ('HR', 'Employee', 'View Employee Records'),
    ('HR', 'Manager', 'View Employee Records'),
    ('HR', 'Manager', 'Edit Employee Records'),
    ('HR', 'Manager', 'View Performance Reviews'),

    ('Finance', 'Employee', 'View Invoices'),
    ('Finance', 'Employee', 'Create Payments'),
    ('Finance', 'Manager', 'View Salaries'),
    ('Finance', 'Manager', 'Approve Payments'),
    ('Finance', 'Manager', 'View Invoices'),

    ('Engineering', 'Employee', 'View Source Code'),
    ('Engineering', 'Employee', 'Edit Source Code'),
    ('Engineering', 'Employee', 'View Technical Documents'),
    ('Engineering', 'Contractor', 'View Technical Documents'),

    ('Marketing', 'Employee', 'View Campaigns'),
    ('Marketing', 'Employee', 'Edit Campaigns'),
    ('Marketing', 'Manager', 'View Customer Records'),
    ('Marketing', 'Manager', 'View Campaigns'),

    ('IT', 'Admin', 'Manage Accounts'),
    ('IT', 'Admin', 'Modify System Settings'),
]

for dept, role, permission in policies:
    RolePermission.objects.get_or_create(
        department=Department.objects.get(name=dept),
        role=role,
        permission=Permission.objects.get(name=permission)
    )

print("Role policies created")


# Create fictional employees
employees = [
    ('Ananya Sharma', 'HR', 'Manager', 'Active', True),
    ('Rahul Verma', 'Finance', 'Employee', 'Active', True),
    ('Priya Reddy', 'Finance', 'Manager', 'Active', True),
    ('Arjun Rao', 'Engineering', 'Employee', 'Active', True),
    ('Sneha Patel', 'Marketing', 'Employee', 'Active', True),
    ('Karan Mehta', 'IT', 'Admin', 'Active', True),
    ('Neha Singh', 'HR', 'Employee', 'Resigned', True),
    ('Aditya Kumar', 'Engineering', 'Contractor', 'Active', True),
    ('Meera Das', 'Marketing', 'Manager', 'Active', True),
    ('Vikram Joshi', 'Finance', 'Employee', 'Terminated', False),
]

for name, dept, role, status, active in employees:
    email = name.lower().replace(' ', '.') + '@nexora.example'

    Employee.objects.get_or_create(
        email=email,
        defaults={
            'name': name,
            'department': Department.objects.get(name=dept),
            'role': role,
            'status': status,
            'account_active': active,
            'joined_date': date.today() - timedelta(days=365)
        }
    )

print("Employees created")


# Assign normal permissions based on company policy
for employee in Employee.objects.all():

    if employee.account_active:
        allowed = RolePermission.objects.filter(
            department=employee.department,
            role=employee.role
        )

        for item in allowed:
            EmployeePermission.objects.get_or_create(
                employee=employee,
                permission=item.permission
            )

print("Normal permissions assigned")


# Create synthetic permission violations for testing
test_permissions = [
    ('Sneha Patel', 'View Salaries'),
    ('Arjun Rao', 'View Employee Records'),
    ('Rahul Verma', 'Approve Payments'),
    ('Meera Das', 'Manage Accounts'),
]

for employee_name, permission_name in test_permissions:
    employee = Employee.objects.get(name=employee_name)
    permission = Permission.objects.get(name=permission_name)

    EmployeePermission.objects.get_or_create(
        employee=employee,
        permission=permission
    )


# Create an expired temporary permission
employee = Employee.objects.get(name='Aditya Kumar')
permission = Permission.objects.get(name='View Technical Documents')

EmployeePermission.objects.filter(
    employee=employee,
    permission=permission
).update(
    expiry_date=date.today() - timedelta(days=10)
)


# Create sample activity logs
logs = [
    ('Sneha Patel', 'Department changed from Finance to Marketing'),
    ('Neha Singh', 'Employment status changed to Resigned'),
    ('Aditya Kumar', 'Temporary document permission assigned'),
    ('Rahul Verma', 'Payment approval permission assigned'),
]

for employee_name, action in logs:
    ActivityLog.objects.get_or_create(
        employee=Employee.objects.get(name=employee_name),
        action=action
    )

print("Sample activity logs created")

print("\nDatabase setup completed successfully!")
print("Total departments:", Department.objects.count())
print("Total employees:", Employee.objects.count())
print("Total permissions:", Permission.objects.count())
