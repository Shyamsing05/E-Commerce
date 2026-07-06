from django.contrib import admin
from .models import Products,CustomerManagement,Services,ServiceActivation

admin.site.register(Products)
admin.site.register(CustomerManagement)
admin.site.register(Services)
admin.site.register(ServiceActivation)