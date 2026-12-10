from django.urls import path

from .views import (
    ApplicationListCreateView,
    ApplicationStatusUpdateView,
    DepartmentListCreateView,
    InterviewDetailView,
    InterviewListCreateView,
    JobPostingApproveView,
    JobPostingDetailView,
    JobPostingListCreateView,
    LoginView,
    MeView,
    PlacementAnalyticsView,
    RecruiterProfileView,
    RecruiterVerifyView,
    RegisterView,
    SkillListCreateView,
    StudentProfileView,
)

urlpatterns = [
    # Auth
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    # Reference data
    path("departments/", DepartmentListCreateView.as_view(), name="department-list"),
    path("skills/", SkillListCreateView.as_view(), name="skill-list"),
    # Profiles
    path("student/profile/", StudentProfileView.as_view(), name="student-profile"),
    path("recruiter/profile/", RecruiterProfileView.as_view(), name="recruiter-profile"),
    path("recruiters/<int:pk>/verify/", RecruiterVerifyView.as_view(), name="recruiter-verify"),
    # Jobs
    path("jobs/", JobPostingListCreateView.as_view(), name="job-list"),
    path("jobs/<int:pk>/", JobPostingDetailView.as_view(), name="job-detail"),
    path("jobs/<int:pk>/approve/", JobPostingApproveView.as_view(), name="job-approve"),
    # Applications & Interviews
    path("applications/", ApplicationListCreateView.as_view(), name="application-list"),
    path("applications/<int:pk>/status/", ApplicationStatusUpdateView.as_view(), name="application-status"),
    path("interviews/", InterviewListCreateView.as_view(), name="interview-list"),
    path("interviews/<int:pk>/", InterviewDetailView.as_view(), name="interview-detail"),
    # Analytics
    path("analytics/", PlacementAnalyticsView.as_view(), name="placement-analytics"),
]
