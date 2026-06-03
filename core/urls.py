from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('delete-account/', views.DeleteAccountView.as_view(), name='delete-account'),

    # Mock-ресурсы
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/create/', views.ProductCreateView.as_view(), name='product-create'),
    path('orders/', views.OrderListView.as_view(), name='order-list'),

    # Администрирование
    path('admin/resources/', views.ResourceListCreateView.as_view(), name='admin-resources-list'),
    path('admin/resources/<int:pk>/', views.ResourceDetailView.as_view(), name='admin-resources-detail'),
    path('admin/actions/', views.ActionListCreateView.as_view(), name='admin-actions-list'),
    path('admin/actions/<int:pk>/', views.ActionDetailView.as_view(), name='admin-actions-detail'),
    path('admin/permissions/', views.PermissionListCreateView.as_view(), name='admin-permissions-list'),
    path('admin/permissions/<int:pk>/', views.PermissionDetailView.as_view(), name='admin-permissions-detail'),
    path('admin/roles/', views.RoleListCreateView.as_view(), name='admin-roles-list'),
    path('admin/roles/<int:pk>/', views.RoleDetailView.as_view(), name='admin-roles-detail'),
    path('admin/users/<int:pk>/assign-role/', views.UserAssignRoleView.as_view(), name='admin-user-assign-role'),
    path('admin/users/<int:pk>/revoke-role/', views.UserRevokeRoleView.as_view(), name='admin-user-revoke-role'),
]