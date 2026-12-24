from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, User


class UserManager(BaseUserManager):
    def create_user(self, first_name, last_name, ostan, phone, email, nationalCode, password):
        if not first_name:
            raise ValueError('Users must have first_name')
        if not last_name:
            raise ValueError('Users must have last_name')
        if not phone:
            raise ValueError('Users must have phone')
        user = self.model(first_name=first_name, last_name=last_name, ostan=ostan, phone=phone,
                          email=email, nationalCode=nationalCode)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, first_name, last_name, phone, password, **extra_fields):
        extra_fields.setdefault('ostan', 'ستاد')  # Default value
        extra_fields.setdefault('email', '')  # Empty default
        extra_fields.setdefault('nationalCode', '')  # Empty default

        user = self.create_user(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            password=password,
            ostan=extra_fields['ostan'],
            email=extra_fields['email'],
            nationalCode=extra_fields['nationalCode']
        )
        user.is_admin = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    CITY_CHOICES = (
        ('آذربایجان شرقی', 'آذربایجان شرقی'),
        ('آذربایجان غربی', 'آذربایجان غربی'),
        ('اردبیل', 'اردبیل'),
        ('تهران', 'تهران'),
        ('لرستان', 'لرستان'),
        ('ستاد', 'ستاد')
    )

    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    ostan = models.CharField(choices=CITY_CHOICES, blank=True, null=True)
    phone = models.CharField(unique=True, max_length=11)

    email = models.EmailField(unique=True, blank=True, null=True)
    nationalCode = models.CharField(max_length=20, blank=True, null=True)
    profile_img = models.ImageField(upload_to='accounts/profiles/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_driver = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['first_name', 'last_name', ]

    objects = UserManager()

    class Meta:
        verbose_name ='کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        return self.first_name + '' + self.last_name

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()
