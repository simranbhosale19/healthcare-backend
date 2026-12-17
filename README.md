# Healthcare Backend (Django + DRF + PostgreSQL + JWT)

## Setup
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then edit values; generate a secret key below
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"

# create the database (psql)
#   CREATE DATABASE healthcare_db;

python manage.py makemigrations accounts patients doctors mappings
python manage.py migrate
python manage.py runserver
```

## Endpoints
| Method | URL | Notes |
|---|---|---|
| POST | /api/auth/register/ | `{name, email, password}` -> user + tokens |
| POST | /api/auth/login/ | `{email, password}` -> `{access, refresh}` |
| POST | /api/auth/token/refresh/ | `{refresh}` -> new access |
| POST/GET | /api/patients/ | GET returns only your patients |
| GET/PUT/PATCH/DELETE | /api/patients/<id>/ | own patients only (others -> 404) |
| POST/GET | /api/doctors/ | GET returns all doctors |
| GET/PUT/PATCH/DELETE | /api/doctors/<id>/ | edit/delete by creator only |
| POST/GET | /api/mappings/ | `{patient, doctor}`; GET lists mappings of your patients |
| GET | /api/mappings/<patient_id>/ | doctors assigned to that patient |
| DELETE | /api/mappings/<id>/ | remove a mapping |

All endpoints except register/login need `Authorization: Bearer <access>`.

## Example (Postman / curl)
```bash
curl -X POST localhost:8000/api/auth/register/ -H "Content-Type: application/json" \
  -d '{"name":"Asha","email":"asha@example.com","password":"Str0ng!Pass#1"}'

curl -X POST localhost:8000/api/patients/ -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Ravi","age":42,"gender":"M","phone":"9999999999"}'

curl -X POST localhost:8000/api/doctors/ -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Meera Rao","specialization":"Cardiology","email":"meera@hospital.com","experience_years":10}'

curl -X POST localhost:8000/api/mappings/ -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" -d '{"patient":1,"doctor":1}'
```

## Design notes
- Custom `User` model with email as the login field (set before first migration).
- Patients and mappings are scoped to the authenticated user; accessing someone else's record returns 404.
- Doctors are a shared directory (all users can read), but only the creator can edit/delete.
- Errors share one shape: `{"error": "...", "details": {...}}`.
- Duplicate patient-doctor assignment is blocked by a DB unique constraint.
