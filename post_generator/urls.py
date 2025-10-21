from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('scrape/', views.scrape_feeds, name='scrape_feeds')
]