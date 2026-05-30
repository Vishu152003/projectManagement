from django.contrib import admin
from django.utils.html import format_html
from .models import Student, Project, Task

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'enrollment', 'department', 'year')
    list_filter = ('department', 'year')
    search_fields = ('name', 'email', 'enrollment')
    readonly_fields = ('avatar_preview',)

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" style="height: 100px;"/>'.format(obj.avatar.url))
        return "No avatar"
    avatar_preview.short_description = 'Avatar Preview'

admin.site.register(Project)
admin.site.register(Task)
