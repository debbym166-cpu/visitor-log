from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import ResidentProfile, Visit


class ResidentProfileInline(admin.StackedInline):
    model = ResidentProfile
    can_delete = False
    extra = 0


class EstateUserAdmin(UserAdmin):
    inlines = [ResidentProfileInline]


admin.site.unregister(User)
admin.site.register(User, EstateUserAdmin)


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ('visitor_name', 'resident', 'status', 'expected_at', 'recorded_by')
    list_filter = ('status',)
    search_fields = ('visitor_name', 'resident__username', 'resident__first_name', 'resident__last_name')
    readonly_fields = ('requested_at', 'responded_at', 'checked_in_at', 'checked_out_at')
