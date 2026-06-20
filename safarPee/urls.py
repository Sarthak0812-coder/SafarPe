from django.contrib import admin
from django.urls import path
from safarPee import views
from .views import modal1, index
from .views import send_otp, verify_otp


urlpatterns = [
    path("", views.index, name="index"), 
    path("login/", views.login, name="login"),
    path("signup/", views.signup, name="signup"),
    path('logout/', views.logout, name='logout'),
    path('modal1/', views.modal1, name='modal1'),
    path('modal2/', views.modal2, name='modal2'),
    path("send-otp/", views.send_otp, name="send_otp"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),
    path("plantrip/", views.plantrip, name="plantrip"),
    path('viewgrp/', views.viewgrp, name='viewgrp'),
    path('add/', views.add, name='add'),
    path('make_payment/', views.make_payment, name='make_payment'),
    path('dopay/', views.dopay, name='dopay'),
    path('transaction/', views.transaction, name='transaction'),
    path('gettrans/', views.gettrans, name='gettrans'),
    path('payto/', views.payto, name='payto'),
    path('about/', views.about, name='about'),
    path('allgrp/', views.allgrp, name='allgrp'),
    path('description/', views.description, name='description'),
    path('converter/', views.converter, name='converter'),
    
]