from django.contrib.admin import AdminSite


class AutoLocAdminSite(AdminSite):
    site_header = "Administration AutoLoc"
    site_title = "Administration AutoLoc"
    index_title = "Gestion"

    def has_permission(self, request):
        user = request.user
        return (
            user.is_active
            and user.is_staff
            and user.is_superuser
        )


autoloc_admin_site = AutoLocAdminSite(name="autoloc_admin")
