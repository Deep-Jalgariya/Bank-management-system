from django.contrib import admin

# Register your models here.

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import BankAccount, Transaction, Loan

# 1. Custom Inline for BankAccount to show in User Admin
class BankAccountInline(admin.StackedInline):
    model = BankAccount
    extra = 0
    can_delete = False
    readonly_fields = ('account_number', 'created_at')
    fieldsets = (
        (None, {
            'fields': ('account_number', 'balance', 'account_type', 'interest_rate')
        }),
    )

# 2. Custom User Admin with BankAccount inline
class CustomUserAdmin(UserAdmin):
    inlines = [BankAccountInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_account_number')
    list_select_related = ('bankaccount',)
    
    def get_account_number(self, obj):
        return obj.bankaccount.account_number
    get_account_number.short_description = 'Account Number'

# 3. Transaction Admin
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('account', 'transaction_type', 'formatted_amount', 'timestamp', 'short_description')
    list_filter = ('transaction_type', 'timestamp')
    search_fields = ('account__account_number', 'account__user__username', 'description')
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'
    
    def formatted_amount(self, obj):
        return f"${obj.amount:,.2f}"
    formatted_amount.short_description = 'Amount'
    
    def short_description(self, obj):
        return obj.description[:50] + '...' if obj.description else ''
    short_description.short_description = 'Description'

# 4. Loan Admin
class LoanAdmin(admin.ModelAdmin):
    list_display = ('account', 'loan_type', 'formatted_amount', 'interest_rate', 'tenure', 
                   'remaining_balance', 'status', 'created_at')
    list_filter = ('loan_type', 'status', 'created_at')
    search_fields = ('account__account_number', 'account__user__username')
    readonly_fields = ('created_at',)
    actions = ['mark_as_paid']
    
    def formatted_amount(self, obj):
        return f"${obj.loan_amount:,.2f}"
    formatted_amount.short_description = 'Loan Amount'
    
    def remaining_balance(self, obj):
        return f"${obj.remaining_amount:,.2f}"
    remaining_balance.short_description = 'Remaining'
    
    def mark_as_paid(self, request, queryset):
        updated = queryset.update(status='Paid', remaining_amount=0)
        self.message_user(request, f'{updated} loans marked as paid.')

# 5. BankAccount Admin
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ('account_number', 'user_info', 'formatted_balance', 'account_type', 'interest_rate')
    list_filter = ('account_type',)
    search_fields = ('account_number', 'user__username', 'user__first_name', 'user__last_name')
    readonly_fields = ('account_number', 'created_at')
    
    def user_info(self, obj):
        return f"{obj.user.get_full_name()} ({obj.user.username})"
    user_info.short_description = 'User'
    
    def formatted_balance(self, obj):
        return f"${obj.balance:,.2f}"
    formatted_balance.short_description = 'Balance'

# Unregister default User admin and register all models
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
admin.site.register(BankAccount, BankAccountAdmin)
admin.site.register(Transaction, TransactionAdmin)
admin.site.register(Loan, LoanAdmin)