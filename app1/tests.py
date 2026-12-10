from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Department, JobPosting, RecruiterProfile, Skill, StudentProfile, UserProfile

User = get_user_model()


class CampusConnectAPITests(APITestCase):
    def setUp(self):
        self.dept = Department.objects.create(name="Computer Science", code="CSE")
        self.skill = Skill.objects.create(name="Python")

        self.officer = User.objects.create_user(username="officer1", password="password123")
        UserProfile.objects.create(user=self.officer, role=UserProfile.Role.PLACEMENT_OFFICER)

        self.recruiter_user = User.objects.create_user(username="recruiter1", password="password123")
        UserProfile.objects.create(user=self.recruiter_user, role=UserProfile.Role.RECRUITER)
        self.recruiter = RecruiterProfile.objects.create(
            user=self.recruiter_user, company_name="Acme Corp", is_verified=True
        )

        self.student_user = User.objects.create_user(username="student1", password="password123")
        UserProfile.objects.create(user=self.student_user, role=UserProfile.Role.STUDENT)
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            roll_number="CS2026001",
            department=self.dept,
            cgpa=8.5,
            backlogs=0,
            graduation_year=2026,
        )
        self.student.skills.add(self.skill)

    def test_register_and_login(self):
        res = self.client.post(
            "/api/auth/register/",
            {
                "username": "newstudent",
                "email": "new@example.com",
                "password": "password123",
                "role": "STUDENT",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", res.data)

        login_res = self.client.post(
            "/api/auth/login/",
            {"username": "newstudent", "password": "password123"},
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertIn("token", login_res.data)

    def test_job_approval_and_student_application(self):
        self.client.force_authenticate(user=self.recruiter_user)
        job_res = self.client.post(
            "/api/jobs/",
            {
                "title": "Backend Engineer",
                "description": "Django & DRF role",
                "location": "Remote",
                "package_lpa": "12.00",
                "min_cgpa": "7.50",
                "max_backlogs": 0,
                "allowed_departments": [self.dept.id],
                "required_skills": [self.skill.id],
                "deadline": (timezone.now() + timedelta(days=10)).isoformat(),
            },
            format="json",
        )
        self.assertEqual(job_res.status_code, status.HTTP_201_CREATED)
        job_id = job_res.data["id"]

        # Officer approves job
        self.client.force_authenticate(user=self.officer)
        approve_res = self.client.post(f"/api/jobs/{job_id}/approve/", {"status": "APPROVED"})
        self.assertEqual(approve_res.status_code, status.HTTP_200_OK)
        self.assertEqual(approve_res.data["status"], "APPROVED")

        # Student sees job as eligible and applies
        self.client.force_authenticate(user=self.student_user)
        list_res = self.client.get("/api/jobs/")
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertTrue(list_res.data[0]["is_eligible"])

        app_res = self.client.post("/api/applications/", {"job": job_id})
        self.assertEqual(app_res.status_code, status.HTTP_201_CREATED)

        # Officer checks analytics
        self.client.force_authenticate(user=self.officer)
        analytics_res = self.client.get("/api/analytics/")
        self.assertEqual(analytics_res.status_code, status.HTTP_200_OK)
        self.assertEqual(analytics_res.data["total_applications"], 1)
