from django.urls import path
from aiis_core import views

urlpatterns = [
    path('', views.institution_list, name='institution_list'),
    path('institution/detail/<int:institution_id>/', views.institution_detail, name='institution_detail'),
    path('intelligence-hub/', views.intelligence_hub, name='intelligence_hub'),
    path('add/', views.add_institution, name='add_institution'),
    path('institution/delete/<int:institution_id>/', views.delete_institution, name='delete_institution'),
    path('institution/edit/<int:institution_id>/', views.edit_institution, name='edit_institution'),
    path('institution/bulk-delete/', views.bulk_delete_institutions, name='bulk_delete_institutions'),
    
    # User Management
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('settings/', views.settings_view, name='settings'),

    # Targeted 4-College Scraper
    path('scrape/trigger/', views.trigger_targeted_scrape, name='trigger_targeted_scrape'),
    path('scrape/status/', views.scrape_status_api, name='scrape_status_api'),
    path('scrape/jobs/', views.scrape_jobs, name='scrape_jobs'),
    path('scrape/rescrape/', views.rescrape_college, name='rescrape_college'),
    path('scrape/history/<int:inst_id>/', views.scrape_history_api, name='scrape_history_api'),
]
