from django.core.management.base import BaseCommand
from stocks.models import Stock
import pandas as pd
import os
from deep_translator import GoogleTranslator
from dateutil import parser

NEWS_CSV = "merolagani_news.csv"
TRANSLATED_CSV = "stock_sentiment_with_translation.csv"

class Command(BaseCommand):
    help = "Translates new news, matches to companies, and updates stock_sentiment_with_translation.csv (no sentiment analysis)"

    def handle(self, *args, **kwargs):
        # Load all news
        if not os.path.exists(NEWS_CSV):
            print(f"{NEWS_CSV} not found!")
            return
        news_df = pd.read_csv(NEWS_CSV, encoding='utf-8')
        news_df = news_df.dropna(subset=["title", "link"]).copy()

        # Load all companies
        companies = list(Stock.objects.values_list("company_name", flat=True))
        cleaned_companies = {company: clean_company_name(company) for company in companies}

        # Load existing translated news
        if os.path.exists(TRANSLATED_CSV):
            translated_df = pd.read_csv(TRANSLATED_CSV, encoding='utf-8')
            existing_links = set(translated_df["link"])
        else:
            translated_df = pd.DataFrame()
            existing_links = set()

        new_records = []
        translator = GoogleTranslator(source='auto', target='en')

        for idx, row in news_df.iterrows():
            if row["link"] in existing_links:
                continue
            try:
                original_title = row["title"]
                original_content = row.get("content", "")

                # Skip if title is missing or not a string
                if not isinstance(original_title, str) or not original_title.strip():
                    continue

                translated_title = translator.translate(original_title)

                if isinstance(original_content, str) and original_content.strip():
                    translated_content = translator.translate(original_content)
                else:
                    translated_content = ""

                clean_title = clean_company_name(translated_title)
                clean_content = clean_company_name(translated_content)
                matched_company = None
                for company, clean_company in cleaned_companies.items():
                    if clean_company and (clean_company in clean_title or clean_company in clean_content):
                        matched_company = company
                        break
                if matched_company:
                    new_records.append({
                        "company": matched_company,
                        "original_title": original_title,
                        "translated_title": translated_title,
                        "original_content": original_content,
                        "translated_content": translated_content,
                        "link": row["link"],
                        "date": row["date"],
                        "image": row.get("image", "")
                    })
                    print(f"Matched: {matched_company} - {translated_title[:100]}...")
            except Exception as e:
                print(f"Error processing news: {e}")
                continue

        # Remove polarity/sentiment columns if present
        if not translated_df.empty:
            translated_df = translated_df.drop(columns=[c for c in translated_df.columns if c in ["polarity", "sentiment"]], errors='ignore')
        if new_records:
            new_df = pd.DataFrame(new_records)
            combined = pd.concat([translated_df, new_df], ignore_index=True).drop_duplicates(subset=["link", "company"])
            combined.to_csv(TRANSLATED_CSV, index=False, encoding="utf-8-sig")
            print(f"✅ {len(new_df)} new sentiment records saved to {TRANSLATED_CSV}")
        else:
            print("No new sentiment data to update.")

def clean_company_name(name):
    import re
    common_words = ['limited', 'ltd', 'company', 'bank', 'finance', 'development', 'holdings']
    name = name.lower()
    for word in common_words:
        name = name.replace(word, '').strip()
    name = re.sub(r'[^a-z0-9\s]', '', name)
    return ' '.join(name.split()) 