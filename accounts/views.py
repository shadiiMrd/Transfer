from axes.models import AccessAttempt
from django.contrib.auth import login, logout, authenticate
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.generic import CreateView , TemplateView
from django.db.models import Sum
from accounts.forms import *
from tracking.models import *


CAPTCHA_AFTER = 2   # بعد از این تعداد تلاش ناموفق برای یک شماره، کپچا لازم می‌شود

class WelcomeView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/welcome.html'

def recent_failures(phone):
    if not phone:
        return 0
    total = AccessAttempt.objects.filter(username=phone).aggregate(n=Sum('failures_since_start'))['n']
    return total or 0



@method_decorator(login_not_required, name='dispatch')
class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('tracking:request')

    def dispatch(self, request, *args, **kwargs):
        # کاربری که قبلاً وارد شده نباید دوباره ثبت‌نام کند
        if request.user.is_authenticated:
            return redirect(self.success_url)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'ثبت‌نام انجام شد. خوش آمدید!')
        return response

class LoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        phone = clean_phone_input(self.request.POST.get('username', ''))
        kwargs['need_captcha'] = recent_failures(phone) >= CAPTCHA_AFTER
        return kwargs


def logIn(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = authenticate(request, phone=data['phone'], password=data['password'])
            if user:
                request.session.set_expiry(10000 if data['remember_me'] else 0)
                login(request, user)
                return redirect('tracking:request')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html',
                  {'form': form})


def logOut(request):
    logout(request)
    return redirect('accounts:login')


def profile(request):
    user = get_object_or_404(User, id=request.user.id)
    return render(request, 'accounts/profile.html',
                  {'user': user})


def editProfile(request):
    user = get_object_or_404(User, id=request.user.id)
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            img = form.cleaned_data.get('remove_profile_img')
            if img:
                if request.user.profile_img:
                    request.user.profile_img.delete(save=False)
                request.user.profile_img = None
            form.save()
            return redirect('accounts:profile')
    else:
        form = EditProfileForm(instance=user)
    return render(request, 'accounts/edit.html',
                  {'user': user, 'form': form})


def remove_profile_img(request):
    if request.method == "POST":
        if request.user.profile_img:
            request.user.profile_img.delete(save=False)
            request.user.profile_img = None
            request.user.save()

    return redirect('accounts:editProfile')


def car_info(request):
    car = Car.objects.filter(user_id=request.user.id).first()
    return render(request, 'accounts/car_info.html',
                  context={'car': car})


def add_car_info(request):
    if request.method == "POST":
        form = AddCarForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            car = Car(user=request.user,
                      name=data['name'],
                      color=data['color'],
                      pelak_1=data['pelak_1'],
                      pelak_2=data['pelak_2'],
                      pelak_3=data['pelak_3'],
                      pelak_4=data['pelak_4'])
            car.save()
            messages.success(request, 'با موفقیت ثبت شد')
            return redirect('accounts:car_info')
    else:
        form = AddCarForm()
    return render(request, 'accounts/car_info_add.html',
                  context={'form': form})


def car_info_edit(request, car_id):
    car = get_object_or_404(Car, id=car_id)

    if request.method == "POST":
        form = CarEditForm(request.POST, instance=car)
        if form.is_valid():
            car.save()
            return redirect('accounts:car_info')
    else:
        form = CarEditForm(instance=car)
    return render(request, 'accounts/car_info_edit.html',
                  context={'form': form})
