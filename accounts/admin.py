from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.contrib import admin
from .forms import *
from .models import *


class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreateForm

    list_display = ('first_name', 'last_name', 'phone', 'nationalCode', 'email', 'ostan')
    list_filter = ('phone',)
    fieldsets = (
        ('user', {'fields': ('phone', 'password')}),
        ('personal information', {'fields': ('profile_img','first_name', 'last_name', 'ostan')}),
        ('extra information', {'fields': ('nationalCode', 'email')}),
        ('access', {'fields': ('is_admin', 'is_driver', 'is_active')})
    )

    add_fieldsets = (
        (None, {'fields': (
            'phone', 'password1', 'password2', 'first_name', 'last_name', 'ostan', 'nationalCode', 'email', 'profile_img',
            'is_admin','is_driver', 'is_active')}),
    )

    ordering = ('phone',)
    filter_horizontal = ()


admin.site.register(User, UserAdmin)
admin.site.unregister(Group)
