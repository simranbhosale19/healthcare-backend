# Healthcare Backend

A REST API for managing patients, doctors, and patient-doctor assignments.

Built using **Django, Django REST Framework (DRF), PostgreSQL, and JWT Authentication** with `djangorestframework-simplejwt`.

## Features

- User registration and login using email and password.
- JWT-based authentication and authorization.
- Patient management (users can manage their own patients).
- Doctor management (shared doctor directory).
- Only the doctor creator can update or delete that doctor.
- Assign doctors to patients and remove assignments.
- Duplicate patient-doctor assignments are prevented.
- Input validation and consistent error responses.
- Environment variables used to protect sensitive configuration.
- 15 automated tests.

## Technologies Used

- Python
- Django
- Django REST Framework
- PostgreSQL
- Simple JWT
- Postman
- Git and GitHub

## Project Structure

```text
healthcare-backend/
│
├── accounts/       # User registration, login and authentication
├── config/         # Django settings and project configuration
├── patients/       # Patient model and APIs
├── doctors/        # Doctor model and APIs
├── mappings/       # Patient-doctor assignment APIs
├── docs/           # Postman collection
│
├── .env.example    # Sample environment configuration
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/simranbhosale19/healthcare-backend.git
cd healthcare-backend
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it using Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For Mac/Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

Open PostgreSQL and execute:

```sql
CREATE DATABASE healthcare_db;
```

### 5. Configure environment variables

Create a `.env` file using the example file.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Mac/Linux:

```bash
cp .env.example .env
```

Open `.env` and configure the following values:

```env
DJANGO_SECRET_KEY=your_secret_key
DEBUG=True

DB_NAME=healthcare_db
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=127.0.0.1
DB_PORT=5432
```

Generate a Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

Use the generated key as the value of `DJANGO_SECRET_KEY`.

**Important:** Never upload your actual `.env` file or database password to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

The server will run at:

http://127.0.0.1:8000/

## API Endpoints

All endpoints except registration and login require JWT authentication.

Add this header to protected requests:

```text
Authorization: Bearer <access_token>
```

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new user |
| POST | `/api/auth/login/` | Login and obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/patients/` | Create a patient |
| GET | `/api/patients/` | List your patients |
| GET | `/api/patients/<id>/` | Retrieve a patient |
| PUT | `/api/patients/<id>/` | Update a patient |
| DELETE | `/api/patients/<id>/` | Delete a patient |
| POST | `/api/doctors/` | Create a doctor |
| GET | `/api/doctors/` | List all doctors |
| GET | `/api/doctors/<id>/` | Retrieve a doctor |
| PUT | `/api/doctors/<id>/` | Update a doctor |
| DELETE | `/api/doctors/<id>/` | Delete a doctor |
| POST | `/api/mappings/` | Assign a doctor to a patient |
| GET | `/api/mappings/` | List patient-doctor mappings |
| GET | `/api/mappings/<patient_id>/` | Get doctors assigned to a patient |
| DELETE | `/api/mappings/<mapping_id>/` | Remove a doctor assignment |

## Example API Requests

### 1. User Registration

**POST** `/api/auth/register/`

```json
{
  "name": "Asha",
  "email": "asha@example.com",
  "password": "StrongPassword123!"
}
```

### 2. User Login

**POST** `/api/auth/login/`

```json
{
  "email": "asha@example.com",
  "password": "StrongPassword123!"
}
```

The response provides access and refresh tokens.

### 3. Create a Patient

**POST** `/api/patients/`

```json
{
  "name": "Ravi Kumar",
  "age": 42,
  "gender": "M",
  "phone": "9999999999",
  "address": "Solapur",
  "medical_history": "Diabetes"
}
```

### 4. Create a Doctor

**POST** `/api/doctors/`

```json
{
  "name": "Pratiksha",
  "specialization": "General Physician",
  "email": "pratiksha@example.com",
  "experience_years": 2
}
```

### 5. Assign a Doctor to a Patient

**POST** `/api/mappings/`

```json
{
  "patient": 1,
  "doctor": 1
}
```

## Authentication

The project uses JSON Web Token (JWT) authentication.

- Register to create an account.
- Login to receive access and refresh tokens.
- Use the access token to access protected endpoints.
- Use the refresh endpoint to obtain a new access token.

## Testing

Run the automated tests using:

```bash
python manage.py test
```

**Test result:** 15 automated tests passed.

## Postman API Testing

The Postman collection is available at:

`docs/postman_collection.json`

To test the APIs:

1. Open Postman.
2. Import `docs/postman_collection.json`.
3. Run the registration request.
4. Run the login request.
5. Copy the access token from the login response.
6. Select Bearer Token authentication for protected requests and paste the access token.
7. Test the patient, doctor, and mapping endpoints.

## Design Notes

- A custom User model uses email as the login field.
- Patients and patient-doctor mappings are scoped to the authenticated user.
- Users cannot access another user's patient records.
- Doctors are available in a shared directory.
- Only the creator of a doctor record can update or delete it.
- Duplicate patient-doctor assignments are prevented using a database unique constraint.
- Custom error handling provides consistent error responses.
- Sensitive configuration is stored in environment variables.

## Author

**Simran Bhosale**

GitHub: https://github.com/simranbhosale19

