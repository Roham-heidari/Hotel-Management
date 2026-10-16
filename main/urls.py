from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("about", views.about_view, name="about"),
    path("contact", views.contact_view, name="contact"),
    path("rooms", views.room_list, name="rooms"),
    path("rooms/<slug:slug>", views.room_detail, name="room_detail"),
    path("rooms/<slug:slug>/reserve", views.reserve_room, name="reservation"),
    path("reservation/<int:pk>/cancel", views.cancel_res, name="cancel_reservation"),
    path("payment/<int:reservation_id>/", views.payment_view, name="payment"),
    path("payment/success/<int:reservation_id>/",views.payment_success,name="reservation-payment-success",),
    path("dashboard", views.dashboard_view, name="dashboard"),
    path("wallet/", views.wallet_view, name="wallet"),
    path("cinema", views.cinema_view, name="cinema"),
    path("pool", views.pool_view, name="pool"),
    path("gym", views.gym_view, name="gym"),
    path("game_room", views.game_view, name="game_room"),
]