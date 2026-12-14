from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard, name='dashboard'),

    path('login/', views.login_view, name='login'),

    path('logout/', views.logout_view, name='logout'),

    path('employees/', views.employees, name='employees'),

    path('permissions/', views.permissions, name='permissions'),

    path(
        'permissions/assign/',
        views.assign_permission,
        name='assign_permission'
    ),

    path(
        'permissions/revoke/<int:assignment_id>/',
        views.revoke_permission,
        name='revoke_permission'
    ),

    path(
        'permissions/matrix/',
        views.permission_matrix,
        name='permission_matrix'
    ),

    path(
        'security-audit/',
        views.security_audit,
        name='security_audit'
    ),

    path(
        'activity-logs/',
        views.activity_logs,
        name='activity_logs'
    ),

]

from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard, name='dashboard'),

    path('login/', views.login_view, name='login'),

    path('logout/', views.logout_view, name='logout'),

    path('employees/', views.employees, name='employees'),

    path('permissions/', views.permissions, name='permissions'),

    path(
        'permissions/assign/',
        views.assign_permission,
        name='assign_permission'
    ),

    path(
        'permissions/revoke/<int:assignment_id>/',
        views.revoke_permission,
        name='revoke_permission'
    ),

    path(
        'permissions/matrix/',
        views.permission_matrix,
        name='permission_matrix'
    ),

    path(
        'security-audit/',
        views.security_audit,
        name='security_audit'
    ),

    path(
        'activity-logs/',
        views.activity_logs,
        name='activity_logs'
    ),

    path(
        'data-import/',
        views.data_import,
        name='data_import'
    ),

]