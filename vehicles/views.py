from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from .forms import *
from .models import Car


def car_add(request):
    # هر کاربر فقط یک ماشین دارد
    if Car.objects.filter(user=request.user).exists():
        messages.info(request, 'شما قبلاً ماشین ثبت کرده‌اید.')
        return redirect('vehicles:car_info')

    form = AddCarForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        car = form.save(commit=False)
        car.user = request.user
        car.save()
        messages.success(request, 'اطلاعات ماشین با موفقیت ثبت شد.')
        return redirect('vehicles:car_info')

    return render(request, 'vehicles/car_form.html', {'form': form})


def car_info(request):
    car = Car.objects.filter(user=request.user).first()
    return render(request, 'vehicles/car_info.html',
                  {'car': car})


def car_edit(request):
    car = get_object_or_404(Car, user=request.user)
    if request.method == 'POST':
        form = EditCarForm(request.POST, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, 'اطلاعات ماشین با موفقیت ویرایش شد.')
            return redirect('vehicles:car_info')
    else:
        form = EditCarForm(instance=car)
    return render(request, 'vehicles/car_form.html', {
        'form': form,
        'title': 'ویرایش اطلاعات خودرو',
        'submit_text': '💾 ذخیره تغییرات',
    })