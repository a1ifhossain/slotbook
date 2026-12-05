from django.urls import path
from django.views.generic import TemplateView
from desk import views

urlpatterns = [
    path("", TemplateView.as_view(template_name="desk/index.html")),
    path("api/schedule/", views.schedule),
    path("api/slots/<int:pk>/bookings/", views.reserve),
    path("api/bookings/<int:pk>/", views.cancel),
]
