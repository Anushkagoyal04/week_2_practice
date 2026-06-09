from django.contrib import admin
from .models import Author, Book


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'book_count', 'created_at']
    search_fields = ['name', 'email']
    readonly_fields = ['created_at']

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Books'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'published_year', 'available', 'created_at']
    list_filter = ['genre', 'available', 'published_year']
    search_fields = ['title', 'author__name', 'isbn']
    list_editable = ['available']
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['author']  # Better for large datasets
