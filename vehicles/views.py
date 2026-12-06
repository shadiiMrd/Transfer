from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import *
from .models import Car

def add_car(request):
    # هر کاربر فقط یک ماشین دارد
    if Car.objects.filter(user=request.user).exists():
        messages.info(request, 'شما قبلاً ماشین ثبت کرده‌اید.')
        return redirect('vehicle:edit_car')

    form = AddCarForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        car = form.save(commit=False)
        car.user = request.user
        car.save()
        messages.success(request, 'اطلاعات ماشین با موفقیت ثبت شد.')
        return redirect('accounts:profile')

    return render(request, 'vehicles/car_info_add.html', {'form': form})