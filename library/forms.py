from django import forms
from .models import Book, Author


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ['name', 'email', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Exclude current instance when editing (to allow saving same email)
        qs = Author.objects.filter(email=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("An author with this email already exists.")
        return email


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'genre', 'published_year', 'isbn', 'description', 'available']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_published_year(self):
        year = self.cleaned_data.get('published_year')
        if year and (year < 1000 or year > 2100):
            raise forms.ValidationError("Please enter a valid year between 1000 and 2100.")
        return year

    def clean_isbn(self):
        isbn = self.cleaned_data.get('isbn')
        if isbn:
            isbn = isbn.replace('-', '').replace(' ', '')
            if len(isbn) not in (10, 13):
                raise forms.ValidationError("ISBN must be 10 or 13 digits.")
        return isbn