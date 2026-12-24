import smtplib
import sys

import requests

send_email = False
TWO = 2
appender = ""
whitespace = " "
new_line_character = "\n"
tesla_stock_details = []

STOCK = "TSLA"
COMPANY_NAME = "Tesla Inc"

my_email = "ask@gmail.com"
my_email_password = "************"
# Can be obtained here: https://www.alphavantage.co/support/#api-key
stock_price_api_url = "https://www.alphavantage.co/query"
stock_price_api_key = "************"
# Can be obtained here: https://newsapi.org/
news_url = "https://newsapi.org/v2/everything"
news_api_key = "************"

stock_price_api_parameters = {
    "function": "TIME_SERIES_DAILY",
    "symbol": STOCK,
    "outputsize": "compact",
    "datatype": "json",
    "apikey": stock_price_api_key
}

news_api_parameters = {
    "q": COMPANY_NAME,
    "apiKey": news_api_key
}

print("Day 36 - 100 Days of Code.")
print("Welcome to Stock Price Monitor.")
stock_price = requests.get(url=stock_price_api_url, params=stock_price_api_parameters)
stock_price.raise_for_status()
try:
    stock_price = stock_price.json()["Time Series (Daily)"]
    # stock_price = demo["Time Series (Daily)"]
    # Markets close on weekends and holidays, so use the two most recent trading dates in the response.
    latest_date, previous_date = sorted(stock_price, reverse=True)[:2]
    latest_stock_price = float(stock_price[latest_date]['4. close'])
    previous_stock_price = float(stock_price[previous_date]['4. close'])
except (KeyError, ValueError):
    sys.exit("Stock prices are not available in the response. Check the API key and the daily request limit.")
percentage_change_in_stock_price = (latest_stock_price - previous_stock_price) * 100 / previous_stock_price
if percentage_change_in_stock_price > 5:
    appender = "INCREASE!"
    send_email = True
elif percentage_change_in_stock_price < -5:
    appender = "DECREASE!"
    send_email = True
appender += (whitespace + COMPANY_NAME + whitespace + str(round(percentage_change_in_stock_price, TWO))
             + "%" + new_line_character)

news_details = requests.get(url=news_url, params=news_api_parameters)
news_details.raise_for_status()
news_details = news_details.json()["articles"][:3]
for article in news_details:
    # The API can return articles without a title or a description.
    title = article.get("title") or "Not available"
    description = article.get("description") or "Not available"
    news = ("Title: " + title.encode('ascii', 'ignore').decode('ascii') + new_line_character
            + "Description: " + description.encode('ascii', 'ignore').decode('ascii'))

    tesla_stock_details.append("Subject: " + appender + new_line_character * TWO + news)

if send_email and not tesla_stock_details:
    print("Steep changes in stock price observed, but no news articles were found. No email will be sent.")
elif send_email:
    print("Steep changes in stock price observed. Email will be sent.")
    with smtplib.SMTP("SMTP.gmail.com") as connection:
        connection.starttls()
        connection.login(user=my_email, password=my_email_password)
        for stock_detail in tesla_stock_details:
            try:
                connection.sendmail(from_addr=my_email, to_addrs=my_email, msg=stock_detail)
            except UnicodeDecodeError:
                pass
else:
    print("Major changes in stock price not seen. No email will be sent.")
