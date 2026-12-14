
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Employee(models.Model):
    ROLE_CHOICES = [
        ('Employee', 'Employee'),
        ('Manager', 'Manager'),
        ('Contractor', 'Contractor'),
        ('Admin', 'Admin'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Resigned', 'Resigned'),
        ('Terminated', 'Terminated'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='Active'
    )
    account_active = models.BooleanField(default=True)
    joined_date = models.DateField()

    def __str__(self):
        return self.name


class Permission(models.Model):
    name = models.CharField(max_length=100, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    sensitivity = models.CharField(
        max_length=10,
        choices=[
            ('Low', 'Low'),
            ('Medium', 'Medium'),
            ('High', 'High'),
        ],
        default='Medium'
    )

    def __str__(self):
        return self.name


class RolePermission(models.Model):
    role = models.CharField(max_length=30, choices=Employee.ROLE_CHOICES)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.department} - {self.role} - {self.permission}"


class EmployeePermission(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    assigned_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee} - {self.permission}"


class ActivityLog(models.Model):
    employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True
    )
    action = models.CharField(max_length=200)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action
