"""
Auto_DjangoWeb_IvanovLev URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.1/topics/http/urls/

Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from auto import forms, views
from django.views.generic.base import RedirectView
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import views as auth_views
from datetime import datetime
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf import settings
 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='home'),
    path('links/', views.links, name='links'),
    path('contacts/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('pool/', views.pool, name='pool'),
    path('registration/', views.registration, name='registration'),
    path('login/', auth_views.LoginView.as_view(
            template_name='Auto_DjangoWeb_IvanovLev/login.html',
            authentication_form=forms.BootstrapAuthenticationForm,
            extra_context={
                'title': 'Вход',
                'year': datetime.now().year,
            },
        ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('blog/', views.blog, name='blog'),
    path('blogpost/<int:parametr>/', views.blogpost, name='blogpost'),
    path('newpost/', views.newpost, name='newpost'),
    path('videopost/', views.videopost, name='videopost'),
    path('catalog/', views.catalog, name='catalog'),
    path('category/<int:category_id>/', views.category, name='category'),
    path('catalog_item/<int:item_id>/', views.catalog_item, name='catalog_item'),
    path('add_category/', views.add_category, name='add_category'),
    path('add_catalog_item/', views.add_catalog_item, name='add_catalog_item'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('checkout/', views.checkout, name='checkout'),
    path('my_orders/', views.my_orders, name='my_orders'),
    path('manager_orders/', views.manager_orders, name='manager_orders'),
    path('order_status/<int:order_id>/', views.order_status, name='order_status'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/catalog/', views.admin_catalog, name='admin_catalog'),
    path('dashboard/catalog/category/<int:category_id>/edit/', views.edit_category, name='edit_category'),
    path('dashboard/catalog/category/<int:category_id>/delete/', views.delete_category, name='delete_category'),
    path('dashboard/catalog/item/<int:item_id>/edit/', views.edit_catalog_item, name='edit_catalog_item'),
    path('dashboard/catalog/item/<int:item_id>/delete/', views.delete_catalog_item, name='delete_catalog_item'),
    path('dashboard/news/', views.admin_news, name='admin_news'),
    path('dashboard/news/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('dashboard/news/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('dashboard/users/register-manager/', views.register_manager, name='register_manager'),
    path('manager/stock/', views.manager_stock, name='manager_stock'),
    path('manager/stock/<int:item_id>/update/', views.stock_update, name='stock_update'),   
    path('my_orders/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    path('dashboard/users/register-client/', views.register_client, name='register_client'),
    path('dashboard/users/<int:user_id>/toggle-role/', views.toggle_role, name='toggle_role'),
    path('cart/remove/<str:key>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<str:key>/', views.cart_update, name='cart_update'),  
    path('cart/add/config/<int:config_id>/', views.cart_add_config, name='cart_add_config'),
    path('dashboard/catalog/item/<int:item_id>/configurations/', views.admin_configurations, name='admin_configurations'),
    path('dashboard/catalog/item/<int:item_id>/configurations/add/', views.add_configuration, name='add_configuration'),
    path('dashboard/configurations/<int:config_id>/edit/', views.edit_configuration, name='edit_configuration'),
    path('dashboard/configurations/<int:config_id>/delete/', views.delete_configuration, name='delete_configuration'),
    path('manager/stock/config/<int:config_id>/update/', views.stock_update_config, name='stock_update_config'),
    # -
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += staticfiles_urlpatterns()