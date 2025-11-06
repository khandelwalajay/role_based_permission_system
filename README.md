# Role Based Permission System (Django + Tailwind)

## Features
- Roles via **Groups**: Admin, Manager, User
- Login/Signup, Logout
- Role-aware **navbar** and protected dashboards
- CRUD on `Project` model using Django permissions
- Admin can **assign roles** to users from UI
- Seed command to create roles & attach permissions

## Quickstart

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

# Initialize project
python manage.py migrate
python manage.py createsuperuser
python manage.py makemigrations core
python manage.py migrate
python manage.py loaddata || true  # optional
python manage.py seed_roles
python manage.py runserver
```

Open: http://127.0.0.1:8000/

## Default Flow
- Sign up a normal user (`/accounts/signup/`) → gets **User** role by default.
- Login as superuser → go to **Assign Roles** to switch user roles.
- Visit **Projects** → actions visible depend on your role.
- Admin can see Admin dashboard; Manager can see Manager dashboard.
