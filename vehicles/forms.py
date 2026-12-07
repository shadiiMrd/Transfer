from django import forms

from vehicles.models import Car


class AddCarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['name', 'color', 'plate_part1', 'plate_letter', 'plate_part3', 'plate_iran']
        labels = {
            'name': 'نوع ماشین',
            'color': 'رنگ',
            'plate_part1': 'دو رقم اول',
            'plate_letter': 'حرف پلاک',
            'plate_part3': 'سه رقم',
            'plate_iran': 'کد ایران',
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'مثلاً پژو ۲۰۶'}),
            'color': forms.TextInput(attrs={'placeholder': 'مثلاً سفید'}),
            'plate_part1': forms.NumberInput(attrs={'placeholder': '12', 'min': 10, 'max': 99}),
            'plate_letter': forms.TextInput(attrs={'placeholder': 'ب', 'maxlength': 2}),
            'plate_part3': forms.NumberInput(attrs={'placeholder': '345', 'min': 100, 'max': 999}),
            'plate_iran': forms.NumberInput(attrs={'placeholder': '67', 'min': 10, 'max': 99}),
        }

    def clean_plate_letter(self):
        letter = self.cleaned_data['plate_letter'].strip()
        return letter.replace('ي', 'ی').replace('ك', 'ک')


class EditCarForm(AddCarForm):
    class Meta(AddCarForm.Meta):
        fields = AddCarForm.Meta.fields + ['is_active']
        labels = {**AddCarForm.Meta.labels, 'is_active': 'ماشین فعال است'}
