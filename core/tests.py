
from datetime import date, timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError

from .models import (
    Department,
    Employee,
    Permission,
    RolePermission,
    EmployeePermission,
    ActivityLog
)

from .audit import run_audit

from .import_data import (
    import_departments,
    import_employees
)


class SecurityAuditTests(TestCase):

    def setUp(self):

        self.department = Department.objects.create(
            name="Finance"
        )

        self.employee = Employee.objects.create(
            name="Test Employee",
            email="test@nexora.example",
            department=self.department,
            role="Employee",
            status="Active",
            account_active=True,
            joined_date=date.today()
        )

        self.permission = Permission.objects.create(
            name="View Salaries",
            department=self.department,
            sensitivity="High"
        )


    # Test orphaned account detection

    def test_orphaned_account(self):

        self.employee.status = "Resigned"
        self.employee.save()

        findings = run_audit()

        self.assertTrue(
            any(
                item['type'] == 'Orphaned Account'
                for item in findings
            )
        )


    # Test excessive permission detection

    def test_excessive_permission(self):

        EmployeePermission.objects.create(
            employee=self.employee,
            permission=self.permission
        )

        findings = run_audit()

        self.assertTrue(
            any(
                item['type'] == 'Excessive Permission'
                for item in findings
            )
        )


    # Test approved permission

    def test_approved_permission(self):

        RolePermission.objects.create(
            department=self.department,
            role="Employee",
            permission=self.permission
        )

        EmployeePermission.objects.create(
            employee=self.employee,
            permission=self.permission
        )

        findings = run_audit()

        self.assertFalse(
            any(
                item['type'] == 'Excessive Permission'
                for item in findings
            )
        )


    # Test expired permission detection

    def test_expired_permission(self):

        EmployeePermission.objects.create(
            employee=self.employee,
            permission=self.permission,
            expiry_date=date.today() - timedelta(days=5)
        )

        findings = run_audit()

        self.assertTrue(
            any(
                item['type'] == 'Expired Permission'
                for item in findings
            )
        )


    # Test permission revocation

    def test_permission_remediation(self):

        assignment = EmployeePermission.objects.create(
            employee=self.employee,
            permission=self.permission
        )

        self.assertTrue(
            any(
                item['type'] == 'Excessive Permission'
                for item in run_audit()
            )
        )

        assignment.is_active = False
        assignment.save()

        self.assertFalse(
            any(
                item['type'] == 'Excessive Permission'
                for item in run_audit()
            )
        )


    # Test disabled former employee account

    def test_disabled_account(self):

        self.employee.status = "Resigned"
        self.employee.account_active = False
        self.employee.save()

        findings = run_audit()

        self.assertFalse(
            any(
                item['type'] == 'Orphaned Account'
                for item in findings
            )
        )


    # Test privilege creep

    def test_privilege_creep(self):

        marketing = Department.objects.create(
            name="Marketing"
        )

        self.employee.department = marketing
        self.employee.save()

        EmployeePermission.objects.create(
            employee=self.employee,
            permission=self.permission
        )

        ActivityLog.objects.create(
            employee=self.employee,
            action="Department changed from Finance to Marketing"
        )

        self.assertTrue(
            any(
                item['type'] == 'Privilege Creep'
                for item in run_audit()
            )
        )


    # Test separation of duties

    def test_separation_of_duties(self):

        for name in ["Create Payments", "Approve Payments"]:

            permission = Permission.objects.create(
                name=name,
                department=self.department,
                sensitivity="High"
            )

            EmployeePermission.objects.create(
                employee=self.employee,
                permission=permission
            )

        self.assertTrue(
            any(
                item['type'] == 'Separation of Duties Violation'
                for item in run_audit()
            )
        )


class AuthenticationTests(TestCase):

    def setUp(self):

        self.admin = User.objects.create_user(
            username="testadmin",
            password="TestPassword123!",
            is_staff=True
        )

        self.regular_user = User.objects.create_user(
            username="regularuser",
            password="TestPassword123!"
        )


    # Unauthenticated access

    def test_unauthenticated_access(self):

        response = self.client.get('/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)


    # Authorized administrator access

    def test_admin_access(self):

        self.client.force_login(self.admin)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)


    # Unauthorized regular user

    def test_regular_user_access(self):

        self.client.force_login(self.regular_user)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 302)


    # Protect data import page

    def test_import_page_protection(self):

        response = self.client.get('/data-import/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)


class DataImportTests(TestCase):

    # Valid CSV import

    def test_valid_department_import(self):

        file = SimpleUploadedFile(
            "departments.csv",
            b"name\nFinance\nHR\n"
        )

        result = import_departments(file)

        self.assertEqual(result['created'], 2)
        self.assertEqual(Department.objects.count(), 2)


    # Invalid CSV columns

    def test_invalid_columns(self):

        file = SimpleUploadedFile(
            "departments.csv",
            b"wrong_column\nFinance\n"
        )

        with self.assertRaises(ValidationError):
            import_departments(file)


    # Duplicate department prevention

    def test_duplicate_department(self):

        Department.objects.create(name="Finance")

        file = SimpleUploadedFile(
            "departments.csv",
            b"name\nFinance\n"
        )

        result = import_departments(file)

        self.assertEqual(result['skipped'], 1)
        self.assertEqual(Department.objects.count(), 1)


    # Test transaction rollback

    def test_import_rollback(self):

        Department.objects.create(name="HR")

        content = (
            "name,email,department,role,status,"
            "account_active,joined_date\n"
            "Test One,test@nexora.example,HR,"
            "Employee,Active,True,2026-01-01\n"
            "Test Two,test@nexora.example,HR,"
            "Employee,Active,True,2026-01-01\n"
        )

        file = SimpleUploadedFile(
            "employees.csv",
            content.encode('utf-8')
        )

        with self.assertRaises(ValidationError):
            import_employees(file)

        self.assertEqual(Employee.objects.count(), 0)
