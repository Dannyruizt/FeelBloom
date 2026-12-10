from django.urls import path

from .views import DeviceDetailView, DeviceListView

urlpatterns = [
    path("", DeviceListView.as_view(), name="devices"),
    path("<str:token>/", DeviceDetailView.as_view(), name="device-detail"),
]
