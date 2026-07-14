import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

def get_price_from_aliexpress(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')

        price_tag = soup.select_one('.product-price-value')
        if not price_tag:
            price_tag = soup.find('span', itemprop='price')

        if price_tag:
            price_str = price_tag.text.strip()
            price = float(re.sub(r'[^\d.]', '', price_str.split('$')[-1]))
            return price
    except Exception:
        pass
    return None

def get_price_from_amazon(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')

        price_tag = soup.select_one('.a-price .a-offscreen')
        if not price_tag:
            price_tag = soup.select_one('#priceblock_ourprice')
        if not price_tag:
            price_tag = soup.select_one('.a-price-whole')

        if price_tag:
            price_str = price_tag.text.strip()
            price = float(re.sub(r'[^\d.]', '', price_str))
            return price
    except Exception:
        pass
    return None

def get_price_from_ozon(url):
    # Ozon requires a headless browser – Premium feature
    return None

def get_price_from_wildberries(url):
    # Wildberries requires a headless browser – Premium feature
    return None

def get_price(url):
    try:
        domain = urlparse(url).netloc
        if 'ozon.ru' in domain:
            return get_price_from_ozon(url)
        elif 'wildberries.ru' in domain or 'wildberries.by' in domain:
            return get_price_from_wildberries(url)
        elif 'aliexpress.com' in domain or 'aliexpress.ru' in domain:
            return get_price_from_aliexpress(url)
        elif 'amazon.com' in domain or 'amazon.de' in domain or 'amazon.co.uk' in domain:
            return get_price_from_amazon(url)
        elif 'ebay.com' in domain:
            # eBay parser can be added later
            return None
        else:
            return None
    except Exception:
        return None