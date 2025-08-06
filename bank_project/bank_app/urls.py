from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('logout/', views.user_logout, name='logout'),
    
    # Dashboard and transactions
    path('dashboard/', views.dashboard, name='dashboard'),
    path('deposit/', views.deposit, name='deposit'),
    path('withdraw/', views.withdraw, name='withdraw'),
    path('transfer/', views.transfer, name='transfer'),
    path('transactions/', views.transaction_history, name='transaction_history'),
    
    # Account management
    path('change-pin/', views.change_pin, name='change_pin'),
    path('verify-pin-change/', views.verify_pin_change, name='verify_pin_change'),
    
    # Loan features
    path('apply-loan/', views.apply_loan, name='apply_loan'),
    path('view-loans/', views.view_loans, name='view_loans'),
    path('repay-loan/<int:loan_id>/', views.repay_loan, name='repay_loan'),
    path('loan-prediction/', views.loan_prediction, name='loan_prediction'),
]