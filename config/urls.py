from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('app1.urls')),

    # Frontend pages (from Designs/)
    path('', TemplateView.as_view(template_name='login.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login-page'),
    path('student/', TemplateView.as_view(template_name='student_dashboard.html'), name='student-dashboard'),
    path('student/jobs/', TemplateView.as_view(template_name='jobs.html'), name='jobs-page'),
    path('student/applications/', TemplateView.as_view(template_name='applications.html'), name='applications-page'),
    path('student/profile/', TemplateView.as_view(template_name='profile.html'), name='profile-page'),
    path('logout/', TemplateView.as_view(template_name='logout.html'), name='logout-page'),
    path('analytics/', TemplateView.as_view(template_name='analytics.html'), name='analytics-page'),
    path('recruiter/', TemplateView.as_view(template_name='recruiter_dashboard.html'), name='recruiter-dashboard'),
    path('officer/', TemplateView.as_view(template_name='officer_dashboard.html'), name='officer-dashboard'),
    path('admin-dashboard/', TemplateView.as_view(template_name='admin_dashboard.html'), name='admin-dashboard'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
