from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class BankAccount(models.Model):
    ACCOUNT_TYPES = (
        ('Savings', 'Savings'),
        ('Current', 'Current'),
        ('Fixed Deposit', 'Fixed Deposit'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    account_number = models.BigIntegerField(unique=True)
    balance = models.FloatField(default=1000, validators=[MinValueValidator(1000)])
    account_type = models.CharField(max_length=50, choices=ACCOUNT_TYPES, default='Savings')
    interest_rate = models.FloatField(default=3.2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.account_number} - {self.user.get_full_name()}"

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('Deposit', 'Deposit'),
        ('Withdrawal', 'Withdrawal'),
        ('Transfer Sent', 'Transfer Sent'),
        ('Transfer Received', 'Transfer Received'),
        ('Loan', 'Loan'),
        ('Loan Repayment', 'Loan Repayment'),
        ('Interest', 'Interest'),
        ('Penalty', 'Penalty'),
    )
    
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPES)
    amount = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.account.account_number} - {self.transaction_type} - {self.amount}"

class Loan(models.Model):
    LOAN_TYPES = (
        ('Home Loan', 'Home Loan'),
        ('Gold Loan', 'Gold Loan'),
        ('Personal Loan', 'Personal Loan'),
    )
    
    LOAN_STATUS = (
        ('Active', 'Active'),
        ('Paid', 'Paid'),
        ('Defaulted', 'Defaulted'),
    )
    
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE)
    loan_type = models.CharField(max_length=50, choices=LOAN_TYPES)
    loan_amount = models.FloatField()
    interest_rate = models.FloatField()
    tenure = models.IntegerField()  # in months
    remaining_amount = models.FloatField()
    status = models.CharField(max_length=50, choices=LOAN_STATUS, default='Active')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.account.account_number} - {self.loan_type} - {self.loan_amount}"