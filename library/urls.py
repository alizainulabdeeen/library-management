from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, CategoryViewSet, BookViewSet, BorrowViewSet

router = DefaultRouter()
router.register('users', UserViewSet)
router.register('categories', CategoryViewSet)
router.register('books', BookViewSet)
router.register('borrows', BorrowViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
