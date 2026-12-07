from django import forms
from .models import Account

class RegistrationForm(forms.ModelForm):

    class Meta:
        model = Account
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'password']

    def __init__(self, *args, **kwargs):
        super(RegistrationForm, self).__init__(*args, **kwargs)

        # self.fields['title'].widget.attrs.update({'class':'input', 'placeholder':'Add Title'})
        # self.fields[field].widget.attrs['class'] = 'form-control'
        # self.fields['first_name'].widget.attrs['placeholder'] = 'Enter first name'
        # self.fields['last_name'].widget.attrs['placeholder'] = 'Enter last name'
        # self.fields['phone_number'].widget.attrs['placeholder'] = 'Enter phone number'
        # self.fields['email'].widget.attrs['placeholder'] = 'Enter email address'

        for name,field in self.fields.items():
            field.widget.attrs.update({'class':'form-control'})

    # password = forms.CharField(widget=forms.PasswordInput(attrs={
    #     'placeholder' : 'Enter password',
    # }))
    password = forms.CharField(widget=forms.PasswordInput())

    confirm_password = forms.CharField(widget=forms.PasswordInput())

    def clean(self):
        cleaned_data = super(RegistrationForm, self).clean()
        password =  cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError("Password does not match")

    


