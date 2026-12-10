from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Application,
    Department,
    Interview,
    JobPosting,
    RecruiterProfile,
    Skill,
    StudentProfile,
)
from .permissions import (
    IsPlacementOfficer,
    IsRecruiter,
    IsStudent,
    IsVerifiedRecruiter,
)
from .serializers import (
    ApplicationSerializer,
    DepartmentSerializer,
    InterviewSerializer,
    JobPostingSerializer,
    RecruiterProfileSerializer,
    RegisterSerializer,
    SkillSerializer,
    StudentProfileSerializer,
    UserSerializer,
    check_student_eligibility,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"token": token.key, "user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"detail": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": UserSerializer(user).data})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all().order_by("code")
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsPlacementOfficer()]


class SkillListCreateView(generics.ListCreateAPIView):
    queryset = Skill.objects.all().order_by("name")
    serializer_class = SkillSerializer
    permission_classes = [IsAuthenticated]


class StudentProfileView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(StudentProfile, user=request.user)
        return Response(StudentProfileSerializer(profile).data)

    def post(self, request):
        if hasattr(request.user, "student_profile"):
            return Response(
                {"detail": "Student profile already exists. Use PATCH/PUT to update."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = StudentProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request):
        profile = get_object_or_404(StudentProfile, user=request.user)
        serializer = StudentProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class RecruiterProfileView(APIView):
    permission_classes = [IsRecruiter]

    def get(self, request):
        profile = get_object_or_404(RecruiterProfile, user=request.user)
        return Response(RecruiterProfileSerializer(profile).data)

    def post(self, request):
        if hasattr(request.user, "recruiter_profile"):
            return Response(
                {"detail": "Recruiter profile already exists. Use PATCH to update."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = RecruiterProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request):
        profile = get_object_or_404(RecruiterProfile, user=request.user)
        serializer = RecruiterProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class RecruiterVerifyView(APIView):
    permission_classes = [IsPlacementOfficer]

    def post(self, request, pk):
        recruiter = get_object_or_404(RecruiterProfile, pk=pk)
        recruiter.is_verified = bool(request.data.get("is_verified", True))
        recruiter.save()
        return Response(RecruiterProfileSerializer(recruiter).data)


class JobPostingListCreateView(generics.ListCreateAPIView):
    serializer_class = JobPostingSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsVerifiedRecruiter()]

    def get_queryset(self):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        if role == "STUDENT":
            return JobPosting.objects.filter(status=JobPosting.Status.APPROVED).order_by("-created_at")
        if role == "RECRUITER":
            return JobPosting.objects.filter(recruiter__user=user).order_by("-created_at")
        return JobPosting.objects.all().order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user.recruiter_profile)


class JobPostingDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = JobPosting.objects.all()
    serializer_class = JobPostingSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsVerifiedRecruiter()]


class JobPostingApproveView(APIView):
    permission_classes = [IsPlacementOfficer]

    def post(self, request, pk):
        job = get_object_or_404(JobPosting, pk=pk)
        new_status = request.data.get("status", JobPosting.Status.APPROVED)
        if new_status not in JobPosting.Status.values:
            return Response(
                {"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST
            )
        job.status = new_status
        job.save()
        return Response(JobPostingSerializer(job, context={"request": request}).data)


class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsStudent()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        if role == "STUDENT":
            return Application.objects.filter(student__user=user).order_by("-applied_at")
        if role == "RECRUITER":
            return Application.objects.filter(job__recruiter__user=user).order_by("-applied_at")
        return Application.objects.all().order_by("-applied_at")

    def create(self, request, *args, **kwargs):
        student = get_object_or_404(StudentProfile, user=request.user)
        job = get_object_or_404(
            JobPosting, pk=request.data.get("job"), status=JobPosting.Status.APPROVED
        )
        if Application.objects.filter(student=student, job=job).exists():
            return Response(
                {"detail": "You have already applied for this job."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        eligible, reason = check_student_eligibility(student, job)
        if not eligible:
            return Response({"detail": reason}, status=status.HTTP_400_BAD_REQUEST)

        application = Application.objects.create(student=student, job=job)
        return Response(
            ApplicationSerializer(application).data, status=status.HTTP_201_CREATED
        )


class ApplicationStatusUpdateView(APIView):
    permission_classes = [IsVerifiedRecruiter | IsPlacementOfficer]

    def patch(self, request, pk):
        application = get_object_or_404(Application, pk=pk)
        new_status = request.data.get("status")
        if new_status not in Application.Status.values:
            return Response(
                {"detail": "Invalid application status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        application.status = new_status
        application.save()
        return Response(ApplicationSerializer(application).data)


class InterviewListCreateView(generics.ListCreateAPIView):
    serializer_class = InterviewSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsVerifiedRecruiter | IsPlacementOfficer]

    def get_queryset(self):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        if role == "STUDENT":
            return Interview.objects.filter(application__student__user=user).order_by("scheduled_at")
        if role == "RECRUITER":
            return Interview.objects.filter(application__job__recruiter__user=user).order_by("scheduled_at")
        return Interview.objects.all().order_by("scheduled_at")


class InterviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Interview.objects.all()
    serializer_class = InterviewSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsVerifiedRecruiter | IsPlacementOfficer]


class PlacementAnalyticsView(APIView):
    permission_classes = [IsPlacementOfficer]

    def get(self, request):
        return Response(
            {
                "total_students": StudentProfile.objects.count(),
                "total_recruiters": RecruiterProfile.objects.count(),
                "verified_recruiters": RecruiterProfile.objects.filter(is_verified=True).count(),
                "total_jobs": JobPosting.objects.count(),
                "approved_jobs": JobPosting.objects.filter(status=JobPosting.Status.APPROVED).count(),
                "total_applications": Application.objects.count(),
                "selected_applications": Application.objects.filter(
                    status=Application.Status.SELECTED
                ).count(),
                "scheduled_interviews": Interview.objects.count(),
            }
        )
