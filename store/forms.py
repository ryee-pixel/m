from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    """Form đăng ký tài khoản"""
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(max_length=50, required=True, label='Họ')
    last_name = forms.CharField(max_length=50, required=True, label='Tên')
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Thêm class Bootstrap cho các field
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['placeholder'] = field.label


class CheckoutForm(forms.Form):
    """Form thanh toán"""
    full_name = forms.CharField(
        max_length=100, 
        label='Họ và tên',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập họ và tên'
        })
    )
    phone = forms.CharField(
        max_length=15, 
        label='Số điện thoại',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập số điện thoại'
        })
    )
    address = forms.CharField(
        label='Địa chỉ giao hàng',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập địa chỉ giao hàng',
            'rows': 3
        })
    )
    # Them vao cuoi file store/forms.py

from django.contrib.auth.forms import PasswordChangeForm

class ProfileForm(forms.ModelForm):
    """Form cap nhat thong tin ca nhan"""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class ReviewForm(forms.Form):
    """Form danh gia sach"""
    rating = forms.ChoiceField(
        choices=[(i, f'{i} sao') for i in range(1, 6)],
        label='So sao',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    comment = forms.CharField(
        label='Binh luan',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Viet binh luan cua ban ve cuon sach nay...',
            'rows': 4
        })
    )


class CustomPasswordChangeForm(PasswordChangeForm):
    """Form doi mat khau tuy chinh"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'