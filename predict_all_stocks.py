import os
import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.layers import InputLayer
from tensorflow.keras.mixed_precision import DTypePolicy
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime, timedelta
import logging
import django
import ta
import json
from django.db import transaction
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'StockSanket.settings')
django.setup()
from stocks.models import Stock, StockPrediction

# Configure logging to handle both file and console output
log_dir = 'logs'
os.makedirs(log_dir, exist_ok=True)

# Create formatters
file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
console_formatter = logging.Formatter('%(levelname)s - %(message)s')

# Create handlers
file_handler = logging.FileHandler(os.path.join(log_dir, 'prediction.log'), encoding='utf-8')
console_handler = logging.StreamHandler(sys.stdout)

# Set formatters
file_handler.setFormatter(file_formatter)
console_handler.setFormatter(console_formatter)

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

# Constants
SEQUENCE_LENGTH = 30  # Changed from 60 to match training sequence length
N_FEATURES = 8
PREDICTION_DAYS = 30    # For short-term prediction
HISTORICAL_DAYS = 100  # For historical data
SHORT_TERM_DAYS = 5    # For short-term prediction

# Custom InputLayer class to handle version mismatch
class CustomInputLayer(InputLayer):
    def __init__(self, input_shape=None, batch_size=None, dtype=None, input_tensor=None, sparse=False, name=None, ragged=False, type_spec=None, **kwargs):
        if 'batch_shape' in kwargs:
            input_shape = kwargs.pop('batch_shape')[1:]
        super().__init__(input_shape=input_shape, batch_size=batch_size, dtype=dtype, 
                        input_tensor=input_tensor, sparse=sparse, name=name, 
                        ragged=ragged, type_spec=type_spec, **kwargs)

def load_stock_data(symbol):
    """Load and preprocess stock data"""
    try:
        csv_path = f"stock_history/{symbol}.csv"
        logging.info(f"Loading data from {csv_path}")
        
        if not os.path.exists(csv_path):
            logging.error(f"No data file found for {symbol}")
            return None
            
        df = pd.read_csv(csv_path)
        logging.info(f"Successfully loaded {len(df)} rows for {symbol}")
        
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date').reset_index(drop=True)

        import ta  # Make sure ta is installed

        df['sma_10'] = ta.trend.sma_indicator(df['Close'], window=10)
        df['ema_10'] = ta.trend.ema_indicator(df['Close'], window=10)
        df['rsi'] = ta.momentum.rsi(df['Close'], window=14)
        df['macd'] = ta.trend.macd_diff(df['Close'])
        df = df.dropna()

        
        # Select only the required features (4 features)
        features = ['Open', 'High', 'Low', 'Close', 'sma_10', 'ema_10', 'rsi', 'macd']
        data = df[features].values

        
        # Normalize data
        scaler = MinMaxScaler()
        scaled_data = scaler.fit_transform(data)
        
        return scaled_data, scaler, df['Date'].values, df[features + ['Date', 'Volume']]  # Return only relevant columns
    except Exception as e:
        logging.error(f"Error loading data for {symbol}: {str(e)}")
        return None

def create_sequences(data, seq_length):
    """Create sequences for LSTM input"""
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i:(i + seq_length)])
        y.append(data[i + seq_length, 3])  # Close price is at index 3
    return np.array(X), np.array(y)

def make_predictions(model, last_sequence, scaler, days):
    """Make predictions for specified number of days"""
    predictions = []
    current_sequence = last_sequence.copy()
    
    for i in range(days):
        # Reshape for model input
        current_sequence_reshaped = current_sequence.reshape((1, SEQUENCE_LENGTH, N_FEATURES))
        
        # Make prediction
        next_pred = model.predict(current_sequence_reshaped, verbose=0)[0]
        
        # Create a full feature vector for the next day
        next_day_features = current_sequence[-1].copy()
        next_day_features[0] = next_pred[0]  # Open
        next_day_features[1] = next_pred[1]  # High
        next_day_features[2] = next_pred[2]  # Low
        next_day_features[3] = next_pred[3]  # Close
        
        # Add to predictions
        predictions.append(next_day_features)
        
        # Update sequence for next prediction
        current_sequence = np.roll(current_sequence, -1, axis=0)
        current_sequence[-1] = next_day_features
        
        if i % 10 == 0:
            logging.info(f"Generated prediction {i+1}/{days}")
    
    # Inverse transform predictions
    predictions = np.array(predictions)
    predictions = scaler.inverse_transform(predictions)
    
    return predictions

def store_predictions(symbol, short_term_preds, long_term_preds, dates):
    """Store predictions using Django ORM"""
    try:
        stock_obj = Stock.objects.get(symbol=symbol)
        # Store short-term predictions
        for i in range(len(short_term_preds)):
            StockPrediction.objects.update_or_create(
                stock=stock_obj,
                date=dates[i],
                defaults={'predicted_price': float(short_term_preds[i][3])}
            )
        # Only store long-term predictions if provided
        if long_term_preds is not None:
            for i in range(len(long_term_preds)):
                StockPrediction.objects.update_or_create(
                    stock=stock_obj,
                    date=dates[i],
                    defaults={'predicted_price': float(long_term_preds[i][3])}
                )
        logging.info(f"Successfully stored predictions for {symbol}")
    except Exception as e:
        logging.error(f"Error storing predictions for {symbol}: {str(e)}")

def save_predictions(symbol, historical_data, predictions, dates):
    """Save predictions and historical data to JSON"""
    try:
        # Create predictions directory if it doesn't exist
        os.makedirs(f'predictions/{symbol}', exist_ok=True)
        
        # Prepare historical data (ensure up to 100 points)
        historical = []
        for i in range(min(100, len(historical_data))):
            row = historical_data.iloc[-(i+1)]
            historical.append({
                'date': row['Date'].strftime('%Y-%m-%d'),
                'close': round(float(row['Close']), 2),
                'open': round(float(row['Open']), 2),
                'high': round(float(row['High']), 2),
                'low': round(float(row['Low']), 2),
                'volume': int(row['Volume']) if 'Volume' in row else 0
            })
        
        # Prepare predictions
        predicted = []
        for i in range(PREDICTION_DAYS):
            predicted.append({
                'date': dates[i].strftime('%Y-%m-%d'),
                'open': round(float(predictions[i][0]), 2),
                'high': round(float(predictions[i][1]), 2),
                'low': round(float(predictions[i][2]), 2),
                'close': round(float(predictions[i][3]), 2)
            })
        
        # Create final JSON structure with correct keys
        output = {
            'symbol': symbol,
            'historical': historical,
            'predicted': predicted
        }
        
        # Save to JSON file
        json_path = f'predictions/{symbol}/{symbol}.json'
        with open(json_path, 'w') as f:
            json.dump(output, f, indent=4)
        
        logging.info(f"Successfully saved predictions to {json_path}")
        
    except Exception as e:
        logging.error(f"Error saving predictions for {symbol}: {str(e)}")

def main():
    try:
        # Calculate next trading day
        next_trading_day = datetime.today()
        while next_trading_day.weekday() in [4, 5]:  # Skip Friday and Saturday
            next_trading_day += timedelta(days=1)

        logging.info(f"Starting predictions from next trading day: {next_trading_day.strftime('%Y-%m-%d')}")

        # Load the trained model without compilation
        logging.info("Loading trained model...")
        try:
            model = load_model('best_model_testING2.h5', compile=False, custom_objects={'CustomInputLayer': CustomInputLayer})
            logging.info("Successfully loaded model")
        except Exception as e:
            logging.error(f"Failed to load model: {str(e)}")
            return

        # Get list of all stock symbols
        stock_dir = 'stock_history'
        if not os.path.exists(stock_dir):
            logging.error(f"Stock history directory not found: {stock_dir}")
            return

        stock_files = [f.replace('.csv', '') for f in os.listdir(stock_dir) if f.endswith('.csv')]
        if not stock_files:
            logging.error("No stock files found in stock_history directory")
            return

        logging.info(f"Found {len(stock_files)} stock files to process")
        
        for symbol in stock_files:
            try:
                logging.info(f"Processing {symbol}")
                
                # Load and preprocess data
                result = load_stock_data(symbol)
                if result is None:
                    logging.warning(f"Skipping {symbol} due to data loading issues")
                    continue
                    
                scaled_data, scaler, dates, historical_data = result
                
                # Create sequences
                X, y = create_sequences(scaled_data, SEQUENCE_LENGTH)
                
                if len(X) < SEQUENCE_LENGTH:
                    logging.warning(f"Insufficient data for {symbol}")
                    continue
                    
                # Get last sequence for prediction
                last_sequence = scaled_data[-SEQUENCE_LENGTH:]
                
                # Generate predictions
                logging.info(f"Generating predictions for {symbol} starting from {next_trading_day.strftime('%Y-%m-%d')}")
                short_term_preds = make_predictions(model, last_sequence, scaler, SHORT_TERM_DAYS)
                
                # Generate future dates starting from next trading day
                future_dates = []
                current_date = next_trading_day
                days_predicted = 0
                
                while days_predicted < PREDICTION_DAYS:
                    if current_date.weekday() not in [4, 5]:  # Skip Friday and Saturday
                        future_dates.append(current_date)
                        days_predicted += 1
                    current_date += timedelta(days=1)
                
                # Store predictions
                store_predictions(symbol, short_term_preds, None, future_dates)
                
                # Save predictions to JSON
                save_predictions(symbol, historical_data, short_term_preds, future_dates)
                
                logging.info(f"Successfully completed processing for {symbol}")
                logging.info(f"Predicted dates: {[d.strftime('%Y-%m-%d') for d in future_dates]}")
                
            except Exception as e:
                logging.error(f"Error processing {symbol}: {str(e)}")
                continue
            
    except Exception as e:
        logging.error(f"An error occurred in main: {str(e)}")
        raise

if __name__ == "__main__":
    main()