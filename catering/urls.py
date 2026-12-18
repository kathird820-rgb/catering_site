from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu, name="menu"),
    path("book/", views.book, name="book"),
    path("booked/<int:pk>/", views.booked, name="booked"),
    path("calculator/", views.calculator, name="calculator"),
    path("planner/", views.planner, name="planner"),
    path("review/", views.review, name="review"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/export.csv", views.export_bookings, name="export_bookings"),
]