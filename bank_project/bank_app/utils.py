import random
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_squared_error, r2_score
from django.core.cache import cache

def generate_account_number():
    while True:
        account_number = random.randint(10000000000, 99999999999)
        return account_number

def generate_otp():
    return random.randint(1000, 9999)

def calculate_emi(loan_amount, interest_rate, tenure):
    monthly_interest_rate = (interest_rate / 12) / 100
    emi = (loan_amount * monthly_interest_rate * (1 + monthly_interest_rate) ** tenure) / ((1 + monthly_interest_rate) ** tenure - 1)
    return emi

def train_loan_models():
    # Generate synthetic data for loan prediction
    np.random.seed(42)
    n_samples = 1000
    
    # Features: loan_amount, tenure, income, credit_score
    loan_amounts = np.random.uniform(1000, 1000000, n_samples)
    tenures = np.random.randint(1, 120, n_samples)
    incomes = np.random.uniform(1000, 50000, n_samples)
    credit_scores = np.random.randint(300, 850, n_samples)
    
    # Target: interest_rate (based on some business logic)
    interest_rates = (
        5 + 
        (loan_amounts / 100000) * 2 + 
        (120 - tenures) * 0.1 + 
        (850 - credit_scores) * 0.02 + 
        (50000 - incomes) * 0.0001 +
        np.random.normal(0, 1, n_samples)
    )
    interest_rates = np.clip(interest_rates, 5, 20)
    
    # Create DataFrame
    data = pd.DataFrame({
        'loan_amount': loan_amounts,
        'tenure': tenures,
        'income': incomes,
        'credit_score': credit_scores,
        'interest_rate': interest_rates
    })
    
    # Split data
    X = data[['loan_amount', 'tenure', 'income', 'credit_score']]
    y = data['interest_rate']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train Linear Regression
    lr_model = LinearRegression()
    lr_model.fit(X_train, y_train)
    lr_pred = lr_model.predict(X_test)
    lr_mse = mean_squared_error(y_test, lr_pred)
    lr_r2 = r2_score(y_test, lr_pred)
    
    # Train Decision Tree
    dt_model = DecisionTreeRegressor(max_depth=5, random_state=42)
    dt_model.fit(X_train, y_train)
    dt_pred = dt_model.predict(X_test)
    dt_mse = mean_squared_error(y_test, dt_pred)
    dt_r2 = r2_score(y_test, dt_pred)
    
    # Polynomial Regression (degree=2)
    poly = PolynomialFeatures(degree=2)
    X_poly = poly.fit_transform(X_train)
    X_test_poly = poly.transform(X_test)
    poly_model = LinearRegression()
    poly_model.fit(X_poly, y_train)
    poly_pred = poly_model.predict(X_test_poly)
    poly_mse = mean_squared_error(y_test, poly_pred)
    poly_r2 = r2_score(y_test, poly_pred)
    
    # Store models in cache
    cache.set('lr_model', lr_model, timeout=None)
    cache.set('dt_model', dt_model, timeout=None)
    cache.set('poly_model', poly_model, timeout=None)
    cache.set('poly_features', poly, timeout=None)
    
    return {
        'Linear Regression': {'MSE': lr_mse, 'R2': lr_r2},
        'Decision Tree': {'MSE': dt_mse, 'R2': dt_r2},
        'Polynomial Regression': {'MSE': poly_mse, 'R2': poly_r2}
    }

def predict_loan_interest(data):
    # Get models from cache
    lr_model = cache.get('lr_model')
    dt_model = cache.get('dt_model')
    poly_model = cache.get('poly_model')
    poly_features = cache.get('poly_features')
    
    if None in [lr_model, dt_model, poly_model, poly_features]:
        # If models not found, train them first
        train_loan_models()
        lr_model = cache.get('lr_model')
        dt_model = cache.get('dt_model')
        poly_model = cache.get('poly_model')
        poly_features = cache.get('poly_features')
    
    # Prepare input data
    input_data = pd.DataFrame([[
        data['loan_amount'],
        data['tenure'],
        data['income'],
        data['credit_score']
    ]], columns=['loan_amount', 'tenure', 'income', 'credit_score'])
    
    # Make predictions
    lr_pred = lr_model.predict(input_data)[0]
    dt_pred = dt_model.predict(input_data)[0]
    
    # For polynomial regression
    input_poly = poly_features.transform(input_data)
    poly_pred = poly_model.predict(input_poly)[0]
    
    return {
        'Linear Regression': max(5, min(20, lr_pred)),
        'Decision Tree': max(5, min(20, dt_pred)),
        'Polynomial Regression': max(5, min(20, poly_pred))
    }