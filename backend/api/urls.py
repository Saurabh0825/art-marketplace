
from django.urls import path, include
from rest_framework import routers
from .views import (
    RegisterView, LoginView, ArtworkListCreate, ArtworkRetrieveUpdateDestroy,
    CartListCreate, CartItemDetail, ArtworkUploadView, CreateOrderView,
    UserOrdersList, AdminArtworkViewSet, AdminOrderViewSet, OrderStatusViewSet, OrderHistoryView
)

router = routers.DefaultRouter()
router.register(r'admin/artworks', AdminArtworkViewSet, basename='admin-artworks')
router.register(r'admin/statuses', OrderStatusViewSet, basename='admin-statuses')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('artworks/', ArtworkListCreate.as_view()),
    path('artworks/<int:pk>/', ArtworkRetrieveUpdateDestroy.as_view()),
    path('artworks/upload/', ArtworkUploadView.as_view()),
    path('cart/', CartListCreate.as_view()),
    path('cart/<int:pk>/', CartItemDetail.as_view()),
    path('orders/', CreateOrderView.as_view()),
    path('orders/list/', UserOrdersList.as_view()),
    path('admin/orders/', AdminOrderViewSet.as_view({'get':'list'})),
    path('admin/orders/<int:pk>/', AdminOrderViewSet.as_view({'get':'retrieve'})),
    path('admin/orders/<int:pk>/status/', AdminOrderViewSet.as_view({'patch':'status'})),
    path('orders/<int:order_id>/history/', OrderHistoryView.as_view()),
]
