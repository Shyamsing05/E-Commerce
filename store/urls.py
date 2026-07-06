from django.contrib import admin
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import *



router = DefaultRouter()
router.register("customer",CustomerViewset)
router.register("products",ProductViewset)
router.register("service-activation" ,ServiceActivationViewset)
router.register("service",ServiceViewset)

urlpatterns = [
                 path("dashboard/",DashboardView.as_view(), name="dashboard"),
              ]
urlpatterns += router.urls