
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Book, Author
from .forms import BookForm, AuthorForm


# ─────────────────────────────────────────────
#  HOME
# ─────────────────────────────────────────────

def home(request):
    """Dashboard showing counts and recent books."""
    context = {
        'total_books': Book.objects.count(),
        'total_authors': Author.objects.count(),
        'available_books': Book.objects.filter(available=True).count(),
        'recent_books': Book.objects.select_related('author')[:5],
    }
    return render(request, 'library/home.html', context)


# ─────────────────────────────────────────────
#  BOOK CRUD
# ─────────────────────────────────────────────

def book_list(request):
    """READ — list all books with optional search and filter."""
    books = Book.objects.select_related('author')

    # Search
    query = request.GET.get('q', '')
    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__name__icontains=query) |
            Q(isbn__icontains=query)
        )

    # Genre filter
    genre = request.GET.get('genre', '')
    if genre:
        books = books.filter(genre=genre)

    context = {
        'books': books,
        'query': query,
        'genre': genre,
        'genre_choices': Book.GENRE_CHOICES,
    }
    return render(request, 'library/book_list.html', context)


def book_detail(request, pk):
    """READ — single book detail."""
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'library/book_detail.html', {'book': book})


def book_create(request):
    """CREATE — add a new book."""
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Book "{book.title}" added successfully!')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'action': 'Add'})


def book_update(request, pk):
    """UPDATE — edit an existing book."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Book "{book.title}" updated successfully!')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'action': 'Edit', 'book': book})


def book_delete(request, pk):
    """DELETE — confirm and delete a book."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Book "{title}" deleted.')
        return redirect('book_list')
    return render(request, 'library/book_confirm_delete.html', {'object': book, 'type': 'book'})


# ─────────────────────────────────────────────
#  AUTHOR CRUD
# ─────────────────────────────────────────────

def author_list(request):
    """READ — list all authors."""
    authors = Author.objects.prefetch_related('books')
    query = request.GET.get('q', '')
    if query:
        authors = authors.filter(name__icontains=query)
    return render(request, 'library/author_list.html', {'authors': authors, 'query': query})


def author_detail(request, pk):
    """READ — single author with their books."""
    author = get_object_or_404(Author, pk=pk)
    books = author.books.all()
    return render(request, 'library/author_detail.html', {'author': author, 'books': books})


def author_create(request):
    """CREATE — add a new author."""
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save()
            messages.success(request, f'Author "{author.name}" added!')
            return redirect('author_detail', pk=author.pk)
    else:
        form = AuthorForm()
    return render(request, 'library/author_form.html', {'form': form, 'action': 'Add'})


def author_update(request, pk):
    """UPDATE — edit an author."""
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        form = AuthorForm(request.POST, instance=author)
        if form.is_valid():
            author = form.save()
            messages.success(request, f'Author "{author.name}" updated!')
            return redirect('author_detail', pk=author.pk)
    else:
        form = AuthorForm(instance=author)
    return render(request, 'library/author_form.html', {'form': form, 'action': 'Edit', 'author': author})


def author_delete(request, pk):
    """DELETE — confirm and delete an author (cascades to their books)."""
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        name = author.name
        author.delete()
        messages.success(request, f'Author "{name}" and all their books deleted.')
        return redirect('author_list')
    return render(request, 'library/book_confirm_delete.html', {'object': author, 'type': 'author'})