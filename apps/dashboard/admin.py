from config.admin_site import autoloc_admin_site
from .models import Customer, Category

autoloc_admin_site.register(Customer)
autoloc_admin_site.register(Category)