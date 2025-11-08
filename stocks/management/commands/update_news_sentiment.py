from django.core.management.base import BaseCommand
from stocks.models import Stock
import os
import sys
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoAlertPresentException, UnexpectedAlertPresentException
from webdriver_manager.chrome import ChromeDriverManager
from deep_translator import GoogleTranslator
import re
from dateutil import parser
import traceback

# Configure stdout to handle Unicode
sys.stdout.reconfigure(encoding='utf-8')

CSV_PATH = "merolagani_news.csv"
MATCHED_PATH = "stock_sentiment_news.csv"

class Command(BaseCommand):
    help = "Updates news sentiment from Merolagani"

    def handle(self, *args, **kwargs):
        try:
            print("Starting news update...")
            scrape_latest_news()
            print("News update complete.")
        except Exception as e:
            print(f"Error in news update: {str(e)}")

def clean_company_name(name):
    """Clean company name for better matching"""
    # Remove common words that might interfere with matching
    common_words = ['limited', 'ltd', 'company', 'bank', 'finance', 'development', 'holdings']
    name = name.lower()
    for word in common_words:
        name = name.replace(word, '').strip()
    # Remove special characters and extra spaces
    name = re.sub(r'[^a-z0-9\s]', '', name)
    return ' '.join(name.split())

def dismiss_alert_if_present(driver):
    try:
        WebDriverWait(driver, 2).until(EC.alert_is_present())
        alert = driver.switch_to.alert
        alert.dismiss()  # or alert.accept()
        print("Notification alert dismissed.")
    except TimeoutException:
        # No alert present, this is normal, do nothing
        pass
    except UnexpectedAlertPresentException:
        try:
            alert = driver.switch_to.alert
            alert.dismiss()
            print("Unexpected alert dismissed.")
        except Exception as e:
            print(f"Error dismissing alert: {e}")

def scrape_latest_news():
    print("Starting Merolagani News Scraper...")
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--lang=en-US")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-logging")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--silent")

    try:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        driver.get("https://merolagani.com/NewsList.aspx")
        time.sleep(2)
        dismiss_alert_if_present(driver)

        news_list = []
        seen_links = set()
        attempt = 0
        MAX_ATTEMPTS = 50

        # Load existing news to avoid duplicates
        if os.path.exists(CSV_PATH):
            try:
                existing_df = pd.read_csv(CSV_PATH, encoding='utf-8')
                seen_links = set(existing_df["link"])
            except Exception as e:
                print(f"Warning: Could not read existing CSV: {e}")
                existing_df = pd.DataFrame()

        while attempt < MAX_ATTEMPTS:
            try:
                news_blocks = driver.find_elements(By.CSS_SELECTOR, ".media-news")

                for block in news_blocks:
                    try:
                        title_el = block.find_element(By.CSS_SELECTOR, "h4.media-title a")
                        link = title_el.get_attribute("href")
                        if link in seen_links:
                            continue

                        title = title_el.text.strip()
                        date_raw = block.find_element(By.CSS_SELECTOR, "span.media-label").text.strip()
                        try:
                            dt = parser.parse(date_raw)
                            date = dt.strftime('%Y-%m-%d %H:%M')
                        except Exception:
                            date = date_raw

                        try:
                            content_el = block.find_element(By.CSS_SELECTOR, ".media-content")
                            content = content_el.text.strip()
                        except:
                            content = ""

                        try:
                            image_el = block.find_element(By.CSS_SELECTOR, ".media-wrap img")
                            image_url = image_el.get_attribute("src")
                        except Exception:
                            image_url = ""

                        news_list.append({
                            "title": title,
                            "content": content,
                            "link": link,
                            "date": date,
                            "image": image_url,
                        })
                        seen_links.add(link)
                        print(f"Scraped: {title[:100]}...")

                    except Exception as e:
                        print(f"Warning: Error scraping news block: {e}")
                        continue

                # Try to click 'Load More' if present
                try:
                    load_more = driver.find_element(By.XPATH, "//a[contains(text(),'Load More')]")
                    if load_more.is_displayed():
                        driver.execute_script("arguments[0].scrollIntoView(true);", load_more)
                        driver.execute_script("arguments[0].click();", load_more)
                        time.sleep(2)
                        dismiss_alert_if_present(driver)
                        attempt += 1
                    else:
                        print("No more news to load.")
                        break
                except Exception as e:
                    print(f"Warning: Error clicking 'Load More': {e}")
                    break

            except Exception as e:
                print(f"Error during scraping: {e}")
                break

        driver.quit()

        # Save new news
        if news_list:
            new_df = pd.DataFrame(news_list)
            if os.path.exists(CSV_PATH):
                try:
                    old_df = pd.read_csv(CSV_PATH, encoding='utf-8')
                    combined_df = pd.concat([old_df, new_df]).drop_duplicates(subset=["link"]).reset_index(drop=True)
                except Exception as e:
                    print(f"Warning: Could not read existing CSV, creating new one: {e}")
                    combined_df = new_df
            else:
                combined_df = new_df
            
            try:
                combined_df.to_csv(CSV_PATH, index=False, encoding='utf-8')
                print(f"Saved {len(news_list)} new news items")
            except Exception as e:
                print(f"Error saving CSV: {e}")
        else:
            print("No new news found")

    except Exception as e:
        print(f"Error in scrape_latest_news: {e}")
        traceback.print_exc()
        if 'driver' in locals():
            driver.quit()

if __name__ == "__main__":
    scrape_latest_news()
