@echo off
cd /d "C:\Users\Bishal\Desktop\Final Project\StockSanket"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Create log folder if it doesn’t exist
if not exist logs (
    mkdir logs
)

REM Get current date
set CURDATE=%date:~10,4%-%date:~4,2%-%date:~7,2%

REM Run update_stock_history and log it
echo Running update_stock_history...
python manage.py update_stock_history >> logs\update_%CURDATE%.log 2>&1

REM Run prediction script and log it
echo Running predict_all_stocks.py...
python predict_all_stocks.py >> logs\predict_%CURDATE%.log 2>&1

REM  Run news update script and log it
echo Running update_news_sentiment.py
python manage.py update_news_sentiment >> logs\update_news_sentiment_%CURDATE%.log 2>&1

REM  Run news update script and log it
echo Running update_sentiment_translation.py
python manage.py update_sentiment_translation >> logs\update_sentiment_translation_%CURDATE%.log 2>&1

REM Deactivate environment
call venv\Scripts\deactivate.bat
