from rest_framework import viewsets, permissions, serializers
from django.contrib.auth.models import User
from .models import Category, Book, Borrow
from .serializers import UserSerializer, CategorySerializer, BookSerializer, BorrowSerializer
from .permissions import IsAdmin, IsStaff, IsStudent


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsStaff() | IsAdmin()]
        return [permissions.IsAuthenticated()]


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsStaff() | IsAdmin()]
        return [permissions.IsAuthenticated()]


class BorrowViewSet(viewsets.ModelViewSet):
    queryset = Borrow.objects.all()
    serializer_class = BorrowSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated(), IsStaff() | IsAdmin()]
        elif self.action == 'list':
            if self.request.user.is_staff or self.request.user.is_superuser:
                return [permissions.IsAuthenticated()]
            else:
                return [permissions.IsAuthenticated(), IsStudent()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.is_staff:
            return Borrow.objects.all()
        return Borrow.objects.filter(member=user)

    def perform_create(self, serializer):
        book = serializer.validated_data['book']
        member = serializer.validated_data['member']

        if book.available_copies <= 0:
            raise serializers.ValidationError("No copies of this book are currently available.")


        serializer.save(borrowed_by=self.request.user, member=member)

        Book.objects.filter(pk=book.pk, available_copies__gt=0).update(available_copies=F('available_copies') - 1)

    def perform_update(self, serializer):
        instance_before = Borrow.objects.get(pk=serializer.instance.pk)
        instance = serializer.save()

        
        if not instance_before.returned_date and instance.returned_date:
            Book.objects.filter(pk=instance.book.pk).update(available_copies=F('available_copies') + 1)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.is_staff:
            return Borrow.objects.all()
        return Borrow.objects.filter(member=user)
    