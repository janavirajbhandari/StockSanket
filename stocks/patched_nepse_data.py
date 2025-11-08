import time
import pandas as pd
import bs4 as BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Updated ChromeDriver path
CHROMEDRIVER_PATH = r"C:\Users\Bishal\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"

options = webdriver.ChromeOptions()
options.add_argument('headless')
options.add_argument('window-size=1920x1080')
options.add_argument("disable-gpu")
options.add_experimental_option('excludeSwitches', ['enable-logging'])

BASE_URL = "https://www.sharesansar.com/"

class NepseData:
    def __init__(self, scripts: str):
        self.scripts = scripts.upper()  # Convert to uppercase for consistency

    def price_history(self, latest_date=None):
        driver = webdriver.Chrome(service=Service(CHROMEDRIVER_PATH), options=options)
        wait = WebDriverWait(driver, 10)  # 10 second timeout
        
        try:
            # Navigate to the main page
            driver.get(BASE_URL)
            time.sleep(3)  # Give more time for the page to load

            # Search for the stock
            search_box = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Company Name or Symbol']")))
            search_box.clear()
            search_box.send_keys(self.scripts)
            time.sleep(2)

            # Click on the stock symbol
            stock_link = wait.until(EC.element_to_be_clickable((By.XPATH, f"//b[text()='{self.scripts}']")))
            stock_link.click()
            time.sleep(3)

            # Click on Price History tab
            price_history_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Price History']")))
            price_history_tab.click()
            time.sleep(3)

            # Set entries per page to 50
            entries_select = wait.until(EC.element_to_be_clickable((By.XPATH, "//option[text()='50']")))
            entries_select.click()
            time.sleep(3)

            final_df = pd.DataFrame()
            page_count = 0
            max_pages = 60  # Limit to prevent infinite loops

            while page_count < max_pages:
                # Wait for the table to be present
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, "table")))
                
                HTMLPage = BeautifulSoup.BeautifulSoup(driver.page_source, 'html.parser')
                Table = HTMLPage.find('table', class_='table table-hover table-striped table-bordered compact dataTable no-footer')
                
                if not Table:
                    print(f"Could not find data table for: {self.scripts}")
                    break

                Rows = Table.find_all('tr', role="row")
                extracted_data = []

                for i in range(1, len(Rows)):
                    try:
                        Values = Rows[i].find_all('td')
                        if len(Values) == 9:
                            date_str = Values[1].text.strip()
                            row_date = pd.to_datetime(date_str, errors='coerce')
                            
                            if latest_date and row_date <= latest_date:
                                return final_df

                            RowDict = {
                                "Date": date_str,
                                "Open": Values[2].text.strip(),
                                "High": Values[3].text.strip(),
                                "Low": Values[4].text.strip(),
                                "Close": Values[5].text.strip(),
                                "% change": Values[6].text.strip(),
                                "Volume": Values[7].text.strip(),
                                "TurnOver": Values[8].text.strip()
                            }
                            extracted_data.append(RowDict)
                    except Exception as e:
                        print(f"Error processing row {i} for {self.scripts}: {str(e)}")
                        continue

                if not extracted_data:
                    break

                extracted_df = pd.DataFrame(extracted_data)
                final_df = pd.concat([final_df, extracted_df], ignore_index=True)
                page_count += 1

                # Try to click Next button
                try:
                    next_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Next']")))
                    next_btn.click()
                    time.sleep(3)
                except (TimeoutException, NoSuchElementException):
                    break

        except Exception as e:
            print(f"Error scraping {self.scripts}: {str(e)}")
        finally:
            driver.quit()

        return final_df
