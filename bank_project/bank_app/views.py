import time
from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import BankAccount, Transaction, Loan
from .forms import (UserRegistrationForm, DepositForm, WithdrawForm, 
                    TransferForm, ChangePinForm, LoanApplicationForm,
                    LoanRepaymentForm, LoanPredictionForm)
from .utils import (generate_account_number, generate_otp, calculate_emi,
                    train_loan_models, predict_loan_interest)
from django.core.cache import cache
import random

def home(request):
    return render(request, 'bank_app/home.html')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                account = BankAccount.objects.create(
                    user=user,
                    account_number=generate_account_number(),
                    balance=form.cleaned_data['initial_balance'],
                    account_type='Savings'
                )
                Transaction.objects.create(
                    account=account,
                    transaction_type='Deposit',
                    amount=form.cleaned_data['initial_balance'],
                    description='Initial deposit'
                )
                messages.success(request, 'Account created successfully!')
                return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'bank_app/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Generate 6-digit OTP
            otp = str(random.randint(100000, 999999))
            
            # Store in session with clear expiration
            request.session['otp'] = otp
            request.session['otp_generated_at'] = time.time()  # Store generation time
            request.session['username'] = username
            request.session['_auth_user_password'] = password
            request.session.save()  # Force session save
            
            # Debug output
            print(f"Generated OTP for {username}: {otp}")
            print(f"Session ID: {request.session.session_key}")
            
            messages.info(request, f'OTP sent to your registered contact')
            return redirect('verify_otp')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'bank_app/login.html')
def verify_otp(request):
    if request.method == 'POST':
        user_otp = request.POST.get('otp', '').strip()
        stored_otp = str(request.session.get('otp', '')).strip()
        
        print(f"Debug: User OTP: '{user_otp}', Stored OTP: '{stored_otp}'")  # Debug line
        
        if user_otp == stored_otp and user_otp:  # Added check for non-empty OTP
            username = request.session.get('username')
            password = request.session.get('_auth_user_password')
            
            if username and password:
                user = authenticate(request, username=username, password=password)
                
                if user is not None:
                    login(request, user)
                    # Clear session data
                    for key in ['otp', 'username', '_auth_user_password']:
                        if key in request.session:
                            del request.session[key]
                    messages.success(request, 'Login successful!')
                    return redirect('dashboard')
        
        messages.error(request, 'Invalid OTP. Please try again.')
        return redirect('verify_otp')
    
    return render(request, 'bank_app/verify_otp.html')

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def dashboard(request):
    account = BankAccount.objects.get(user=request.user)
    transactions = Transaction.objects.filter(account=account).order_by('-timestamp')[:5]
    loans = Loan.objects.filter(account=account, status='Active')
    
    context = {
        'account': account,
        'transactions': transactions,
        'loans': loans,
    }
    return render(request, 'bank_app/dashboard.html', context)

@login_required
def deposit(request):
    account = BankAccount.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            account.balance += amount
            account.save()
            Transaction.objects.create(
                account=account,
                transaction_type='Deposit',
                amount=amount,
                description='Cash deposit'
            )
            messages.success(request, f'Successfully deposited ${amount:.2f}')
            return redirect('dashboard')
    else:
        form = DepositForm()
    
    return render(request, 'bank_app/deposit.html', {'form': form})

@login_required
def withdraw(request):
    account = BankAccount.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = WithdrawForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            
            if amount > account.balance:
                messages.error(request, 'Insufficient funds')
            else:
                account.balance -= amount
                
                # Check for minimum balance penalty
                if account.balance < 1000:
                    penalty = 100
                    account.balance -= penalty
                    Transaction.objects.create(
                        account=account,
                        transaction_type='Penalty',
                        amount=penalty,
                        description='Minimum balance penalty'
                    )
                    messages.warning(request, f'Penalty of ${penalty} applied for falling below minimum balance')
                
                account.save()
                Transaction.objects.create(
                    account=account,
                    transaction_type='Withdrawal',
                    amount=amount,
                    description='Cash withdrawal'
                )
                messages.success(request, f'Successfully withdrew ${amount:.2f}')
                return redirect('dashboard')
    else:
        form = WithdrawForm()
    
    return render(request, 'bank_app/withdraw.html', {'form': form})

@login_required
def transfer(request):
    account = BankAccount.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            recipient_account_number = form.cleaned_data['recipient_account']
            amount = form.cleaned_data['amount']
            description = form.cleaned_data['description']
            
            try:
                recipient_account = BankAccount.objects.get(account_number=recipient_account_number)
            except BankAccount.DoesNotExist:
                messages.error(request, 'Recipient account not found')
                return render(request, 'bank_app/transfer.html', {'form': form})
            
            if amount > account.balance:
                messages.error(request, 'Insufficient funds')
            else:
                # Perform transfer
                with transaction.atomic():
                    # Deduct from sender
                    account.balance -= amount
                    account.save()
                    Transaction.objects.create(
                        account=account,
                        transaction_type='Transfer Sent',
                        amount=amount,
                        description=f'Transfer to {recipient_account.user.get_full_name()} ({recipient_account_number}): {description}'
                    )
                    
                    # Add to recipient
                    recipient_account.balance += amount
                    recipient_account.save()
                    Transaction.objects.create(
                        account=recipient_account,
                        transaction_type='Transfer Received',
                        amount=amount,
                        description=f'Transfer from {account.user.get_full_name()} ({account.account_number}): {description}'
                    )
                
                messages.success(request, f'Successfully transferred ${amount:.2f} to account {recipient_account_number}')
                return redirect('dashboard')
    else:
        form = TransferForm()
    
    return render(request, 'bank_app/transfer.html', {'form': form})

@login_required
def transaction_history(request):
    account = BankAccount.objects.get(user=request.user)
    transactions = Transaction.objects.filter(account=account).order_by('-timestamp')
    
    return render(request, 'bank_app/transaction_history.html', {'transactions': transactions})

@login_required
def change_pin(request):
    if request.method == 'POST':
        form = ChangePinForm(request.POST)
        if form.is_valid():
            new_pin = form.cleaned_data['new_pin']
            confirm_pin = form.cleaned_data['confirm_pin']
            
            if new_pin == confirm_pin:
                # Generate and verify OTP
                otp = generate_otp()
                request.session['change_pin_otp'] = otp
                request.session['new_pin'] = new_pin
                messages.info(request, f'Your OTP is: {otp}')
                return redirect('verify_pin_change')
            else:
                messages.error(request, 'PINs do not match')
    else:
        form = ChangePinForm()
    
    return render(request, 'bank_app/change_pin.html', {'form': form})

@login_required
def verify_pin_change(request):
    if request.method == 'POST':
        user_otp = request.POST.get('otp', '')
        stored_otp = str(request.session.get('change_pin_otp', ''))
        new_pin = request.session.get('new_pin')
        
        if user_otp == stored_otp and new_pin:
            user = request.user
            user.set_password(new_pin)
            user.save()
            
            # Update session
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            
            del request.session['change_pin_otp']
            del request.session['new_pin']
            
            messages.success(request, 'PIN changed successfully!')
            return redirect('dashboard')
        
        messages.error(request, 'Invalid OTP')
        return redirect('change_pin')
    
    return render(request, 'bank_app/verify_pin_change.html')

@login_required
def apply_loan(request):
    account = BankAccount.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = LoanApplicationForm(request.POST)
        if form.is_valid():
            loan_type = form.cleaned_data['loan_type']
            loan_amount = form.cleaned_data['loan_amount']
            tenure = form.cleaned_data['tenure']
            
            # Determine interest rate based on loan type
            interest_rates = {
                'Home Loan': 8.5,
                'Gold Loan': 10.0,
                'Personal Loan': 12.0
            }
            interest_rate = interest_rates.get(loan_type, 12.0)
            
            # Create loan
            Loan.objects.create(
                account=account,
                loan_type=loan_type,
                loan_amount=loan_amount,
                interest_rate=interest_rate,
                tenure=tenure,
                remaining_amount=loan_amount
            )
            
            # Credit loan amount to account
            account.balance += loan_amount
            account.save()
            
            Transaction.objects.create(
                account=account,
                transaction_type='Loan',
                amount=loan_amount,
                description=f'{loan_type} disbursement'
            )
            
            emi = calculate_emi(loan_amount, interest_rate, tenure)
            messages.success(request, f'Loan approved! EMI: ${emi:.2f}')
            return redirect('dashboard')
    else:
        form = LoanApplicationForm()
    
    return render(request, 'bank_app/apply_loan.html', {'form': form})

@login_required
def view_loans(request):
    account = BankAccount.objects.get(user=request.user)
    loans = Loan.objects.filter(account=account).order_by('-created_at')
    
    # Calculate EMI for each loan
    for loan in loans:
        loan.emi = calculate_emi(loan.loan_amount, loan.interest_rate, loan.tenure)
    
    return render(request, 'bank_app/view_loans.html', {'loans': loans})

@login_required
def repay_loan(request, loan_id):
    try:
        loan = Loan.objects.get(id=loan_id, account__user=request.user)
    except Loan.DoesNotExist:
        messages.error(request, 'Loan not found')
        return redirect('view_loans')
    
    account = BankAccount.objects.get(user=request.user)
    emi = calculate_emi(loan.loan_amount, loan.interest_rate, loan.tenure)
    
    if request.method == 'POST':
        form = LoanRepaymentForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            
            if amount > account.balance:
                messages.error(request, 'Insufficient funds')
            else:
                with transaction.atomic():
                    # Deduct from account
                    account.balance -= amount
                    account.save()
                    
                    # Update loan
                    loan.remaining_amount -= amount
                    if loan.remaining_amount <= 0:
                        loan.status = 'Paid'
                    loan.save()
                    
                    # Record transaction
                    Transaction.objects.create(
                        account=account,
                        transaction_type='Loan Repayment',
                        amount=amount,
                        description=f'Repayment for {loan.loan_type} (ID: {loan.id})'
                    )
                
                messages.success(request, f'Successfully repaid ${amount:.2f} towards loan')
                return redirect('view_loans')
    else:
        form = LoanRepaymentForm(initial={'amount': emi})
    
    return render(request, 'bank_app/repay_loan.html', {
        'form': form,
        'loan': loan,
        'emi': emi,
        'account': account
    })

@login_required
def loan_prediction(request):
    if request.method == 'POST':
        form = LoanPredictionForm(request.POST)
        if form.is_valid():
            # Get form data
            loan_data = {
                'loan_amount': form.cleaned_data['loan_amount'],
                'tenure': form.cleaned_data['tenure'],
                'income': form.cleaned_data['income'],
                'credit_score': form.cleaned_data['credit_score'],
            }
            
            # Train models if not already trained
            if not cache.get('lr_model'):
                train_loan_models()
            
            # Get predictions
            predictions = predict_loan_interest(loan_data)
            
            # Calculate EMI for each prediction
            results = []
            for model_name, rate in predictions.items():
                emi = calculate_emi(
                    loan_data['loan_amount'],
                    rate,
                    loan_data['tenure']
                )
                results.append({
                    'model': model_name,
                    'interest_rate': f"{rate:.2f}%",
                    'emi': f"${emi:.2f}"
                })
            
            return render(request, 'bank_app/loan_prediction_result.html', {
                'form': form,
                'results': results,
                'loan_amount': loan_data['loan_amount'],
                'tenure': loan_data['tenure']
            })
    else:
        form = LoanPredictionForm()
    
    return render(request, 'bank_app/loan_prediction.html', {'form': form})