from django.contrib import admin

from .models import (
    Application,
    Department,
    Interview,
    JobPosting,
    RecruiterProfile,
    Skill,
    StudentProfile,
    UserProfile,
)

admin.site.register(Department)
admin.site.register(Skill)
admin.site.register(UserProfile)
admin.site.register(StudentProfile)
admin.site.register(RecruiterProfile)
admin.site.register(JobPosting)
admin.site.register(Application)
admin.site.register(Interview)
