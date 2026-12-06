from captcha.fields import CaptchaField
from django.contrib.auth.forms import ReadOnlyPasswordHashField, PasswordResetForm
from django.contrib.auth.forms import BaseUserCreationForm, AuthenticationForm
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm

from tracking.models import *
from django import forms
import re

error = {
    'required': 'cant be null'
}

DIGIT_MAP = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

MAX_IMG_SIZE = 2 * 1024 * 1024


def normalize_digits(value):
    return value.translate(DIGIT_MAP).strip()


def clean_phone_input(value):
    return re.sub(r'[\s\-]', '', normalize_digits(value or ''))


def is_valid_national_code(code):
    """الگوریتم رسمی بررسی صحت کد ملی ۱۰ رقمی."""
    if not re.fullmatch(r'\d{10}', code) or len(set(code)) == 1:
        return False
    total = sum(int(code[i]) * (10 - i) for i in range(9))
    remainder = total % 11
    check = int(code[9])
    return check == remainder if remainder < 2 else check == 11 - remainder


class UserCreateForm(forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Password confirmation', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'ostan', 'phone', 'email', 'nationalCode')

    def clean_password2(self):
        data = self.cleaned_data
        if data['password1'] and data['password2'] and data['password1'] != data['password2']:
            raise forms.ValidationError('Passwords don\'t match')
        return data['password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password2'])
        if commit:
            user.save()
        return user


class UserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField()

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'nationalCode', 'ostan', 'email')

    def clean_password(self):
        return self.initial['password']


class SignUpForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'ostan', 'email', 'nationalCode', 'is_driver')

        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'phone': 'شماره موبایل',
            'ostan': 'استان',
            'email': 'ایمیل',
            'nationalCode': 'کدملی',
            'is_driver': 'راننده هستید؟',
        }
        error_messages = {
            'phone': {'unique': 'این شماره موبایل قبلاً ثبت شده است.'},
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['password1'].label = 'رمز عبور'
            self.fields['password2'].label = 'تکرار رمز عبور'
            self.fields['ostan'].choices = [('', 'انتخاب استان')] + list(User.CITY_CHOICES)

            self.fields['phone'].widget.attrs.update({
                'inputmode': 'numeric',
                'autocomplete': 'tel',
                'placeholder': '09123456789',
            })

            self.fields['nationalCode'].widget.attrs.update({'inputmode': 'numeric'})

        def clean_phone(self):
            phone = re.sub(r'[\s\-]', '', normalize_digits(self.cleaned_data['phone']))
            if not re.fullmatch(r'09\d{9}', phone):
                raise forms.ValidationError('شماره موبایل معتبر نیست. نمونه: 09123456789')
            # بعد از این متد، جنگو خودش یکتا بودن شماره را روی مقدار نرمال‌شده چک می‌کند
            return phone

        def clean_nationalCode(self):
            code = normalize_digits(self.cleaned_data.get('nationalCode') or '')
            if code and not is_valid_national_code(code):
                raise forms.ValidationError('کد ملی معتبر نیست.')
            return code or None


class LoginForm(AuthenticationForm):
    error_messages = {
        # عمداً یک پیام برای «شماره ناموجود» و «رمز اشتباه»
        'invalid_login': 'شماره موبایل یا رمز عبور اشتباه است.',
        'inactive': 'این حساب غیرفعال است. با مدیر سیستم تماس بگیرید.',
    }

    def __init__(self, *args, need_captcha=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'شماره موبایل'
        self.fields['username'].widget.attrs.update({
            'inputmode': 'numeric',
            'autocomplete': 'username',
            'placeholder': '09123456789',
        })
        self.fields['password'].label = 'رمز عبور'

        if need_captcha:
            self.fields['captcha'] = CaptchaField(
                label='کد امنیتی',
                error_messages={'invalid': 'پاسخ کد امنیتی اشتباه است.',
                                'required': 'کد امنیتی را وارد کنید.'},
            )

    def clean_username(self):
        return clean_phone_input(self.cleaned_data['username'])

    def clean(self):
        # اگر فیلدی (مثل کپچا) خطا دارد، رمز را امتحان نکن
        # تا بدون حل کپچا نشود رمز حدس زد.
        if self.errors:
            return self.cleaned_data
        return super().clean()


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('profile_img', 'first_name', 'last_name', 'phone', 'email', 'nationalCode')

        widgets = {
            'profile_img': forms.FileInput(attrs={
                'style': 'display:none;',
                'accept': 'image/*',
            }),
        }

        labels = {
            'profile_img': 'پروفایل',
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'phone': 'شماره تماس',
            'email': 'ایمیل',
            'nationalCode': 'کدملی',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # اسم فایل فعلی رو نگه می‌داریم تا اگه عکس جدید آپلود شد، قبلی پاک بشه
        self._old_img = self.instance.profile_img.name or None

    def clean_profile_img(self):
        uploaded = self.files.get('profile_img')  # فقط اگه فایل جدید آپلود شده
        if uploaded and uploaded.size > MAX_IMG_SIZE:
            raise forms.ValidationError('حجم عکس نباید بیشتر از ۲ مگابایت باشد.')
        return self.cleaned_data.get('profile_img')

    def clean_nationalCode(self):
        code = self.cleaned_data.get('nationalCode')
        if code and (not str(code).isdigit() or len(str(code)) != 10):
            raise forms.ValidationError('کد ملی باید ۱۰ رقم باشد.')
        return code

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            new_name = user.profile_img.name if user.profile_img else None
            # اگه عکس جدید جایگزین شده، فایل قبلی رو از دیسک پاک کن
            if self._old_img and self._old_img != new_name:
                storage = User._meta.get_field('profile_img').storage
                storage.delete(self._old_img)
        return user


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "رمز عبور فعلی"
        self.fields["new_password1"].label = "رمز عبور جدید"
        self.fields["new_password2"].label = "تکرار رمز عبور جدید"
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-input"})
        # autocomplete باعث می‌شود password managerهای مرورگر درست رفتار کنند.
        self.fields["old_password"].widget.attrs["autocomplete"] = "current-password"
        self.fields["new_password1"].widget.attrs["autocomplete"] = "new-password"
        self.fields["new_password2"].widget.attrs["autocomplete"] = "new-password"


class CustomPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].label = "ایمیل"
        self.fields["email"].widget.attrs.update({
            "class": "form-input",
            "autocomplete": "email",
            "placeholder": "example@mail.com",
        })


class CustomSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].label = "رمز عبور جدید"
        self.fields["new_password2"].label = "تکرار رمز عبور جدید"
        for field in self.fields.values():
            field.widget.attrs.update({
                "class": "form-input",
                "autocomplete": "new-password",
            })

"""
class AddCarForm(forms.Form):
    name = forms.CharField(max_length=100, label='نوع ماشین')
    color = forms.CharField(max_length=100, label='رنگ')
    pelak_1 = forms.IntegerField(label='دو رقن اول')
    pelak_2 = forms.CharField(max_length=5, label='حروف پلاک')
    pelak_3 = forms.IntegerField(label='سه رقم دوم')
    pelak_4 = forms.IntegerField(label='کد استان')


class CarEditForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ('name', 'color', 'pelak_1', 'pelak_2', 'pelak_3', 'pelak_4')

        labels = {
            'name': 'نوع ماشین',
            'color': 'رنگ',
            'pelak_1': 'دو رقن اول',
            'pelak_2': 'حروف پلاک',
            'pelak_3': 'سه رقم دوم',
            'pelak_4': 'کد استان',

        }
"""

