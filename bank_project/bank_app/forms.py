from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import BankAccount, Transaction, Loan

class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    initial_balance = forms.FloatField(min_value=1000, initial=1000)
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'initial_balance']

class DepositForm(forms.Form):
    amount = forms.FloatField(min_value=0.01)
    
class WithdrawForm(forms.Form):
    amount = forms.FloatField(min_value=0.01)
    
class TransferForm(forms.Form):
    recipient_account = forms.IntegerField()
    amount = forms.FloatField(min_value=0.01)
    description = forms.CharField(max_length=255, required=False)
    
class ChangePinForm(forms.Form):
    new_pin = forms.CharField(widget=forms.PasswordInput, min_length=4, max_length=4)
    confirm_pin = forms.CharField(widget=forms.PasswordInput, min_length=4, max_length=4)
    
class LoanApplicationForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['loan_type', 'loan_amount', 'tenure']
        
class LoanRepaymentForm(forms.Form):
    amount = forms.FloatField(min_value=0.01)
    
class LoanPredictionForm(forms.Form):
    loan_amount = forms.FloatField(min_value=1000)
    tenure = forms.IntegerField(min_value=1, max_value=120)
    income = forms.FloatField(min_value=1000)
    credit_score = forms.IntegerField(min_value=300, max_value=850)