from rest_framework import status
from rest_framework.test import APITestCase

PASSWORD = "Str0ng!Pass#1"


class BaseAPITest(APITestCase):
    def register_and_login(self, email, name="Test User"):
        r = self.client.post("/api/auth/register/", {"name": name, "email": email, "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        r = self.client.post("/api/auth/login/", {"email": email, "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        return r.data["access"]

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def make_patient(self, **kw):
        data = {"name": "Ravi", "age": 42, "gender": "M"}
        data.update(kw)
        return self.client.post("/api/patients/", data, format="json")

    def make_doctor(self, **kw):
        data = {"name": "Meera Rao", "specialization": "Cardiology",
                "email": "meera@hospital.com", "experience_years": 10}
        data.update(kw)
        return self.client.post("/api/doctors/", data, format="json")


class AuthTests(BaseAPITest):
    def test_register_returns_tokens(self):
        r = self.client.post("/api/auth/register/", {"name": "A", "email": "a@x.com", "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertIn("access", r.data["tokens"])
        self.assertNotIn("password", r.data["user"])

    def test_duplicate_email_rejected(self):
        self.register_and_login("a@x.com")
        r = self.client.post("/api/auth/register/", {"name": "B", "email": "A@x.com", "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_weak_password_rejected(self):
        r = self.client.post("/api/auth/register/", {"name": "A", "email": "a@x.com", "password": "123"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_wrong_password_login(self):
        self.register_and_login("a@x.com")
        r = self.client.post("/api/auth/login/", {"email": "a@x.com", "password": "wrong"}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_protected_endpoints_need_token(self):
        for url in ("/api/patients/", "/api/doctors/", "/api/mappings/"):
            self.assertEqual(self.client.get(url).status_code, 401)


class PatientTests(BaseAPITest):
    def test_crud_and_isolation(self):
        self.auth(self.register_and_login("a@x.com"))
        r = self.make_patient()
        self.assertEqual(r.status_code, 201)
        pid = r.data["id"]
        self.assertEqual(len(self.client.get("/api/patients/").data), 1)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 200)
        r = self.client.put(f"/api/patients/{pid}/", {"name": "Ravi K", "age": 43, "gender": "M"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["age"], 43)

        # another user cannot see it
        self.auth(self.register_and_login("b@x.com"))
        self.assertEqual(self.client.get("/api/patients/").data, [])
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 404)

    def test_validation_error(self):
        self.auth(self.register_and_login("a@x.com"))
        r = self.make_patient(age=500)
        self.assertEqual(r.status_code, 400)
        self.assertIn("error", r.data)

    def test_delete(self):
        self.auth(self.register_and_login("a@x.com"))
        pid = self.make_patient().data["id"]
        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)


class DoctorTests(BaseAPITest):
    def test_shared_read_creator_only_write(self):
        self.auth(self.register_and_login("a@x.com"))
        did = self.make_doctor().data["id"]
        self.auth(self.register_and_login("b@x.com"))
        self.assertEqual(len(self.client.get("/api/doctors/").data), 1)
        self.assertEqual(self.client.get(f"/api/doctors/{did}/").status_code, 200)
        r = self.client.put(f"/api/doctors/{did}/", {"name": "X", "specialization": "Y", "email": "m@h.com"}, format="json")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 403)

    def test_creator_can_update_and_delete(self):
        self.auth(self.register_and_login("a@x.com"))
        did = self.make_doctor().data["id"]
        r = self.client.put(f"/api/doctors/{did}/",
                            {"name": "Meera R", "specialization": "Cardiology", "email": "meera@hospital.com"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 204)

    def test_duplicate_doctor_email(self):
        self.auth(self.register_and_login("a@x.com"))
        self.make_doctor()
        self.assertEqual(self.make_doctor().status_code, 400)


class MappingTests(BaseAPITest):
    def setUp(self):
        self.auth(self.register_and_login("a@x.com"))
        self.pid = self.make_patient().data["id"]
        self.did = self.make_doctor().data["id"]

    def test_assign_list_get_delete(self):
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.did}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        mid = r.data["id"]
        self.assertEqual(len(self.client.get("/api/mappings/").data), 1)
        r = self.client.get(f"/api/mappings/{self.pid}/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[0]["doctor_details"]["id"], self.did)
        self.assertEqual(self.client.delete(f"/api/mappings/{mid}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/mappings/{mid}/").status_code, 404)

    def test_duplicate_assignment_rejected(self):
        self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.did}, format="json")
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.did}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_cannot_map_other_users_patient(self):
        self.auth(self.register_and_login("b@x.com"))
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.did}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get(f"/api/mappings/{self.pid}/").status_code, 404)

    def test_unknown_ids(self):
        r = self.client.post("/api/mappings/", {"patient": 9999, "doctor": self.did}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/api/mappings/9999/").status_code, 404)
