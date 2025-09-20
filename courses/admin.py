from django.contrib import admin
from django.db.models import Count
from django.forms.models import BaseInlineFormSet
from django.core.exceptions import ValidationError
from .models import Student, Instructor, Course, Enrollment

class EnrollmentInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        seen = set()
        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            data = form.cleaned_data
            if not data or data.get('DELETE', False):
                continue
            student = data.get('student')
            if student:
                if student.pk in seen:
                    raise ValidationError("You have added the same student twice in this course.")
                seen.add(student.pk)

class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 1
    fields = ('student', 'enrollment_date', 'grade')
    autocomplete_fields = ('student',)   
    formset = EnrollmentInlineFormSet


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'title', 'instructor', 'enrolled_count')
    inlines = [EnrollmentInline]
    search_fields = ('course_code', 'title', 'instructor__name')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        
        return qs.annotate(_enrolled_count=Count('enrollments', distinct=True))

    def enrolled_count(self, obj):
        return getattr(obj, '_enrolled_count', 0)
    enrolled_count.short_description = 'Enrolled Students'
    enrolled_count.admin_order_field = '_enrolled_count'


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'course_count')
    search_fields = ('name', 'email')
    list_filter = ('department',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_course_count=Count('courses', distinct=True))

    def course_count(self, obj):
        return getattr(obj, '_course_count', 0)
    course_count.short_description = 'Courses'
    course_count.admin_order_field = '_course_count'


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'enrollment_date')
    search_fields = ('name', 'email')    
    list_filter = ('department',)        


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrollment_date', 'grade')
    search_fields = ('student__name', 'student__email', 'course__course_code', 'course__title')
    autocomplete_fields = ('student', 'course')
