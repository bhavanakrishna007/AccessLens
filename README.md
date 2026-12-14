# AccessLens

AccessLens is an Identity and Access Management (IAM) auditing tool built to detect access control violations, unnecessary permissions, and security risks in a simulated corporate environment.

It helps administrators monitor employee access, identify security issues, and manage permissions based on organizational role policies

## Features

AccessLens features a security dashboard for monitoring access violations, managing employee identities, and assigning or revoking permissions through RBAC. It includes automated security detection, severity-based findings, search and filtering, activity logging, CSV imports with validation and rollback, and staff-only authentication.

## Implementation 

1. Clone the repository
   
git clone https://github.com/bhavanakrishna007/AccessLens.git

cd AccessLens

2. Set up the virtual environment
   
python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

3. Configure environment variables
   
Create a .env file using .env.example as a reference.

Generate a Django secret key:

python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

Add the generated key to .env:

DJANGO_SECRET_KEY=your_generated_secret_key

4. Set up the database
   
python manage.py migrate

python manage.py createsuperuser

python seed_data.py

5. Run the application
   
python manage.py runserver

Visit http://127.0.0.1:8000/ and log in using your administrator credentials.

## Security Concepts Implemented

 Identity and Access Management (IAM)
 Role-Based Access Control (RBAC)
 Principle of Least Privilege (PoLP)
 Separation of Duties (SoD)
 Account Lifecycle Management
 Access Governance
 Security Auditing
 Secrets Management
 Input Validation
 CSRF Protection

## Technology Stack

Frontend: HTML5, CSS3, JavaScript
Backend: Python, Django
Database: SQLite
Config & VCS: python-dotenv


## Project Scope and Limitations

This project was built to explore IAM, access governance, and security auditing in a simulated corporate environment. It uses fictional employee data and rule-based security detection without connecting to live enterprise systems. Permission changes and activity logs are managed locally.

## Author

Bhavana Krishna Narendra

GitHub: [bhavanakrishna007](https://github.com/bhavanakrishna007)
