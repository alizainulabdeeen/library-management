from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Category, Book, Borrow


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_staff', 'is_superuser']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'category', 'available_copies']


class BorrowSerializer(serializers.ModelSerializer):
    member = UserSerializer(read_only=True)
    member_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_staff=False, is_superuser=False),
        source='member',
        write_only=True
    )

    book = BookSerializer(read_only=True)
    book_id = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all(), source='book', write_only=True)

    class Meta:
        model = Borrow
        fields = ['id', 'book', 'book_id', 'member', 'member_id', 'borrowed_by', 'borrowed_date', 'returned_date', 'is_returned']
        read_only_fields = ['borrowed_by', 'borrowed_date', 'is_returned']

    def create(self, validated_data):
        validated_data['borrowed_by'] = self.context['request'].user
        return super().create(validated_data)
