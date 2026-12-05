from django import forms
from django.forms import inlineformset_factory
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from .models import Comment, Blog, Category, CatalogItem, Configuration

class PoolForm(forms.Form):
    name = forms.CharField(
        label='Ваше имя',
        min_length=3,
        max_length=50,
        required=True
    )
    
    rating = forms.ChoiceField(
        label='Оценка сайта',
        choices=[(5, '5 - Отлично'), (4, '4 - Хорошо'), (3, '3 - Нормально'), (2, '2 - Плохо'), (1, '1 - Ужасно')],
        widget=forms.RadioSelect,
        initial=5
    )
    
    usability = forms.ChoiceField(
        label='Удобство использования',
        choices=[('Удобно', 'Удобно'), ('Нормально', 'Нормально'), ('Сложно', 'Сложно')],
        required=True
    )
    
    features = forms.MultipleChoiceField(
        label='Что вам понравилось? (можно выбрать несколько)',
        choices=[('Дизайн', 'Дизайн'), ('Содержание', 'Содержание'), ('Быстрая работа', 'Быстрая работа'), ('Удобное меню', 'Удобное меню')],
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    
    recommendations = forms.ChoiceField(
        label='Рекомендуете ли вы сайт?',
        choices=[('Да', 'Да'), ('Нет', 'Нет'), ('Возможно', 'Возможно')],
        widget=forms.RadioSelect,
        required=True
    )
    
    message = forms.CharField(
        label='Ваши пожелания и замечания',
        widget=forms.Textarea(attrs={'rows': 4, 'cols': 40}),
        required=False
    )
    
    contact = forms.BooleanField(
        label='Согласен на получение новостей сайта',
        required=False
    )

class BootstrapAuthenticationForm(AuthenticationForm):
    username = forms.CharField(max_length=254,
                               widget=forms.TextInput({
                                   'class': 'form-control',
                                   'placeholder': 'Имя пользователя'
                               }))
    password = forms.CharField(label=_("Password"),
                               widget=forms.PasswordInput({
                                   'class': 'form-control',
                                   'placeholder': 'Пароль'
                               }))

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        labels = {'text': "Комментарий"}

class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ('title', 'description', 'content', 'image')
        labels = {'title': 'Заголовок', 'description': 'Краткое содержание',
            'content': 'Полное содержание',
            'image': 'Картинка'
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']

class CatalogItemForm(forms.ModelForm):
    class Meta:
        model = CatalogItem
        fields = ['category', 'name', 'short_description', 'full_description', 'price', 'stock', 'image']

class ClientCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        if commit:
            user.save()
        return user

class ManagerCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True
        user.is_superuser = False
        user.is_active = True
        if commit:
            user.save()
        return user

class ConfigurationForm(forms.ModelForm):
    class Meta:
        model = Configuration
        fields = ['name', 'price', 'stock', 'features']

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 2:
            raise forms.ValidationError("Название должно содержать минимум 2 символа.")
        return name

    def clean_price(self):
        price = self.cleaned_data['price']
        if price is not None and price <= 0:
            raise forms.ValidationError("Цена должна быть больше нуля.")
        return price

    def clean_stock(self):
        stock = self.cleaned_data['stock']
        if stock < 0:
            raise forms.ValidationError("Количество не может быть отрицательным.")
        return stock

ConfigurationFormSet = inlineformset_factory(
    CatalogItem,
    Configuration,
    fields=['name', 'price', 'stock', 'features'],
    extra=1,
    can_delete=True,
    widgets={
        'features': forms.Textarea(attrs={'rows': 4}),
    }
)