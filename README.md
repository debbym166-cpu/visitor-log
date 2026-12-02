# Gatehouse visitor log

A Django-based residential estate visitor register. Gate staff record visitor requests, residents approve or decline them, and supervisors can search the visitor movement history.

## Set up on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ to sign in. The Django admin is at http://127.0.0.1:8000/admin/.

## Configure estate accounts

Sign in to Django admin with the superuser account. Create a user for each resident and staff member. The user form has a **Resident profile** section where an administrator can set the role and, for residents, their unit number. Set staff roles to **Gate security** or **Security supervisor** as appropriate. Accounts can then sign in through the main portal.

## Visitor workflow

1. Gate security selects a resident and records the visitor, purpose, and expected arrival. The visit starts as **Awaiting resident**.
2. The resident signs in and approves or declines the request. Residents only see requests for their own account.
3. Gate security records the arrival of an approved visitor and records their departure when they leave.
4. Security supervisors can search the complete movement register by visitor/resident, unit, status, and request date.

Movement records store request, resident response, arrival, and departure times. Visitor phone and ID reference fields are optional; collect only the information the estate needs and restrict supervisor accounts to authorised staff.

## Configuration and deployment

The local defaults use SQLite and Django's development server. Before deployment, set `DJANGO_SECRET_KEY` to a private random value, set `DJANGO_DEBUG=false`, and set `DJANGO_ALLOWED_HOSTS` to the deployment hostnames (comma-separated). Configure a production database, HTTPS, static-file serving, backups, and appropriate retention for visitor data before using this system in a live estate.
