import os
from datetime import datetime
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error
import joblib

from .models import Donation

MODEL_PATH = 'savebite_model.pkl'

def load_donation_data():
    data = list(Donation.objects.values('donor_id', 'category__name', 'quantity', 'created_at', 'status'))
    if not data:
        return pd.DataFrame()
        
    df = pd.DataFrame(data)
    
    # Feature engineering
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['hour'] = df['created_at'].dt.hour
    df['dayofweek'] = df['created_at'].dt.dayofweek
    df['month'] = df['created_at'].dt.month
    
    return df

def train_model():
    df = load_donation_data()
    if df.empty or len(df) < 20:
        return None
        
    le = LabelEncoder()
    df['category__name'] = df['category__name'].fillna('other')
    df['category_enc'] = le.fit_transform(df['category__name'])
    
    features = ['donor_id', 'category_enc', 'hour', 'dayofweek', 'month']
    target = 'quantity'
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Model trained. MAE on test split: {mae}")
    
    joblib.dump({'model': model, 'label_encoder': le}, MODEL_PATH)
    return model

def predict_surplus(donor_id, category='Cooked Food', hour=None, month=None):
    if not os.path.exists(MODEL_PATH):
        train_model()
        
    if not os.path.exists(MODEL_PATH):
        return {'predicted_kg': 0, 'confidence': 'low'}
        
    bundle = joblib.load(MODEL_PATH)
    model = bundle['model']
    le = bundle['label_encoder']
    
    now = datetime.now()
    if hour is None:
        hour = now.hour
    if month is None:
        month = now.month
    dayofweek = now.weekday()
    
    if category in le.classes_:
        category_enc = le.transform([category])[0]
    else:
        category_enc = 0 
        
    input_data = pd.DataFrame([{
        'donor_id': donor_id,
        'category_enc': category_enc,
        'hour': hour,
        'dayofweek': dayofweek,
        'month': month
    }])
    
    pred = model.predict(input_data)[0]
    
    if pred > 5:
        conf = 'high'
    elif pred > 2:
        conf = 'medium'
    else:
        conf = 'low'
        
    return {'predicted_kg': round(float(pred), 2), 'confidence': conf}
