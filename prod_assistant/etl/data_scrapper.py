import os
import csv
import json
import time
import requests
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from prod_assistant.logger.custom_logger import CustomLogger
from prod_assistant.exception.custom_exception import ProductAssistantException
import sys
import re

# Load environment variables
load_dotenv()

class FlipkartScraper:
    """
    Flipkart product and review scraper using Browserless API
    """
    
    def __init__(self):
        """
        Initialize the scraper with Browserless API credentials
        """
        self.logger = CustomLogger().get_logger(__file__)
        self.browserless_api_key = os.getenv("BROWSERLESS_API_KEY")
        
        if not self.browserless_api_key:
            raise ProductAssistantException("BROWSERLESS_API_KEY not found in environment variables", sys)
            
        self.browserless_endpoint = "https://chrome.browserless.io/content"
        self.headers = {
            'Content-Type': 'application/json',
            'Cache-Control': 'no-cache'
        }
        
        # Create data directory if it doesn't exist
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.logger.info("FlipkartScraper initialized successfully")
    
    def _make_browserless_request(self, url: str, wait_for: str = None) -> str:
        """
        Make a request to Browserless API to get page content
        
        Args:
            url: URL to scrape
            wait_for: CSS selector to wait for before capturing content
            
        Returns:
            HTML content of the page
        """
        # Browserless API endpoint with token as query parameter
        browserless_url = f"{self.browserless_endpoint}?token={self.browserless_api_key}"
        
        payload = {
            "url": url
        }
            
        try:
            self.logger.info(f"Making Browserless request to: {url}")
            response = requests.post(
                browserless_url,
                headers=self.headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                self.logger.info("Successfully retrieved page content")
                return response.text
            else:
                self.logger.error(f"Browserless API error: {response.status_code} - {response.text}")
                raise ProductAssistantException(f"Browserless API request failed: {response.status_code}", sys)
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request exception: {str(e)}")
            raise ProductAssistantException(f"Network error during scraping: {str(e)}", sys)
    
    def _extract_product_id(self, url: str) -> str:
        """
        Extract product ID from Flipkart URL
        
        Args:
            url: Flipkart product URL
            
        Returns:
            Product ID string
        """
        try:
            # Extract product ID from URL pattern
            if '/p/' in url:
                product_id = url.split('/p/')[1].split('?')[0]
                return product_id
            elif 'pid=' in url:
                product_id = url.split('pid=')[1].split('&')[0]
                return product_id
            else:
                # Generate a simple ID from URL hash
                import hashlib
                return hashlib.md5(url.encode()).hexdigest()[:16]
        except Exception as e:
            self.logger.warning(f"Could not extract product ID from URL: {url}")
            import hashlib
            return hashlib.md5(url.encode()).hexdigest()[:16]
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text content
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove special characters that might break CSV
        text = text.replace('"', '""')  # Escape quotes for CSV
        return text
    
    def _extract_price(self, price_text: str) -> str:
        """
        Extract numerical price from price text
        
        Args:
            price_text: Raw price text
            
        Returns:
            Cleaned price string
        """
        if not price_text:
            return "0"
        
        # Extract numbers from price text
        price_match = re.search(r'[₹$]?([0-9,]+)', price_text)
        if price_match:
            price = price_match.group(1).replace(',', '')
            return price
        return "0"
    
    def _extract_rating(self, rating_text: str) -> str:
        """
        Extract numerical rating from rating text
        
        Args:
            rating_text: Raw rating text
            
        Returns:
            Rating as string
        """
        if not rating_text:
            return "0"
        
        # Extract rating number
        rating_match = re.search(r'([0-9.]+)', rating_text)
        if rating_match:
            return rating_match.group(1)
        return "0"
    
    def _scrape_product_details(self, product_url: str, review_count: int = 2) -> Dict[str, Any]:
        """
        Scrape detailed product information and reviews
        
        Args:
            product_url: Direct URL to product page
            review_count: Number of reviews to extract
            
        Returns:
            Dictionary with product details
        """
        try:
            # Get product page content
            html_content = self._make_browserless_request(product_url)
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract product details
            product_data = {
                'product_id': self._extract_product_id(product_url),
                'product_title': '',
                'rating': '0',
                'total_reviews': '0',
                'price': '0',
                'top_reviews': 'No reviews available'
            }
            
            # Extract product title (updated selectors for 2024/2025)
            title_selectors = [
                'h1 span',
                'h1',
                '.B_NuCI',
                '._35KyD6', 
                '.VU-ZEz',
                '._6EBuvT',
                '[data-testid="product-title"]',
                '.x2Jnk',
                'h1.x2Jnk span'
            ]
            
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    product_data['product_title'] = self._clean_text(title_elem.get_text())
                    self.logger.info(f"Found title using selector: {selector}")
                    break
            else:
                self.logger.warning("Could not find product title")
            
            # Extract price (updated selectors for 2024/2025)
            price_selectors = [
                '._30jeq3._16Jk6d',
                '._30jeq3',
                '._1_WHN1',
                '.luK1Ed',
                '._1vC4OE',
                '._25b18c',
                '.CEmiEU',
                '._16Jk6d',
                '.Nx9bqj',
                '[data-testid="price"]',
                '.yRaY8j .Nx9bqj'
            ]
            
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text()
                    product_data['price'] = self._extract_price(price_text)
                    self.logger.info(f"Found price using selector: {selector} - Raw: '{price_text}' - Extracted: {product_data['price']}")
                    break
            else:
                self.logger.warning("Could not find product price")
            
            # Extract rating (updated selectors for 2024/2025)
            rating_selectors = [
                '._3LWZlK',
                '.gUuXy-',
                '._1lRcqv',
                '.XQDdHH',
                '._2d4LTz',
                '._1BLPMq',
                '.qUPKTe',
                '[data-testid="rating"]',
                '.XQDdHH .gUuXy-'
            ]
            
            for selector in rating_selectors:
                rating_elem = soup.select_one(selector)
                if rating_elem:
                    product_data['rating'] = self._extract_rating(rating_elem.get_text())
                    break
            
            # Extract total reviews count (updated selectors for 2024/2025)
            review_count_selectors = [
                '._2_R_DZ',
                '._13vcmD',
                '.gUuXy- span',
                '.XQDdHH span',
                '._2d4LTz span',
                '._1BLPMq span',
                '[data-testid="review-count"]',
                '.row span'
            ]
            
            for selector in review_count_selectors:
                review_count_elem = soup.select_one(selector)
                if review_count_elem:
                    review_text = review_count_elem.get_text()
                    # Extract number from text like "1,234 Ratings & 567 Reviews"
                    numbers = re.findall(r'([0-9,]+)', review_text)
                    if numbers:
                        product_data['total_reviews'] = numbers[-1].replace(',', '')
                    break
            
            # Extract top reviews (updated selectors for 2024/2025)
            review_texts = []
            review_selectors = [
                '[data-testid="review-text"]',
                '._2V5EHH',
                '.qwjRop div div',
                '.t-ZTKy div',
                '._2xg6Ul div',
                '.ZmyHeo div',
                '._7eSDEY',
                '._6K-7Co',
                '.RcXBOT',
                '.t-ZTKy'
            ]
            
            for selector in review_selectors:
                review_elements = soup.select(selector)[:review_count]
                if review_elements:
                    for elem in review_elements:
                        review_text = self._clean_text(elem.get_text())
                        if review_text and len(review_text) > 10:  # Filter out very short text
                            review_texts.append(review_text)
                    break
            
            if review_texts:
                product_data['top_reviews'] = ' | '.join(review_texts[:review_count])
            
            # Debug: If extraction failed, save HTML for inspection
            if product_data['price'] == '0' or product_data['rating'] == '0':
                debug_file = os.path.join(self.data_dir, f"debug_product_{product_data['product_id']}.html")
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                self.logger.info(f"Debug: Saved product page HTML to {debug_file}")
            
            self.logger.info(f"Successfully scraped product: {product_data['product_title'][:50]}...")
            return product_data
            
        except Exception as e:
            self.logger.error(f"Error scraping product details: {str(e)}")
            raise ProductAssistantException(f"Failed to scrape product details: {str(e)}", sys)
    
    def scrape_flipkart_products(self, search_query: str, max_products: int = 1, review_count: int = 2) -> List[List[str]]:
        """
        Scrape Flipkart products based on search query
        
        Args:
            search_query: Product search term
            max_products: Maximum number of products to scrape
            review_count: Number of reviews to extract per product
            
        Returns:
            List of product data as lists (for CSV compatibility)
        """
        try:
            self.logger.info(f"Starting scraping for query: '{search_query}' (max_products: {max_products})")
            
            # Construct Flipkart search URL
            encoded_query = quote_plus(search_query)
            search_url = f"https://www.flipkart.com/search?q={encoded_query}"
            
            # Get search results page
            html_content = self._make_browserless_request(search_url, wait_for="._1AtVbE")
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find product links with more comprehensive selectors
            product_links = []
            link_selectors = [
                # Updated Flipkart selectors (2024/2025)
                'a[href*="/p/"]',  # Generic selector for product pages
                '._1fQZEK a',
                '._2kHMtA a',
                '[data-testid="product-link"]',
                '.s1Q9rs a',
                '._3pLy-c a',
                '.CGtC98 a',
                '._13oc-S a',
                '.gUuXy- a',
                '.col a',
                '[data-id] a',
                '.tUxRFH a'
            ]
            
            # Debug: Check what content we got
            self.logger.info(f"Page content length: {len(html_content)}")
            if len(html_content) < 1000:
                self.logger.warning("Received very short content, might be blocked")
            
            for selector in link_selectors:
                elements = soup.select(selector)
                self.logger.info(f"Selector '{selector}' found {len(elements)} elements")
                
                if elements:
                    for elem in elements[:max_products * 3]:  # Get extra links as backup
                        href = elem.get('href')
                        if href and '/p/' in href:
                            full_url = f"https://www.flipkart.com{href}" if href.startswith('/') else href
                            if full_url not in product_links:
                                product_links.append(full_url)
                                self.logger.info(f"Found product link: {full_url}")
                    
                    if product_links:
                        break
            
            # Also try to find any links with product-like patterns
            if not product_links:
                all_links = soup.find_all('a', href=True)
                self.logger.info(f"Total links found on page: {len(all_links)}")
                
                for link in all_links[:50]:  # Check first 50 links
                    href = link.get('href', '')
                    if '/p/' in href and 'pid=' in href:
                        full_url = f"https://www.flipkart.com{href}" if href.startswith('/') else href
                        if full_url not in product_links:
                            product_links.append(full_url)
                            self.logger.info(f"Found product link (backup method): {full_url}")
                            if len(product_links) >= max_products:
                                break
            
            if not product_links:
                self.logger.warning(f"No product links found for query: {search_query}")
                # Debug: Save HTML content to file for inspection
                debug_file = os.path.join(self.data_dir, "debug_search_page.html")
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                self.logger.info(f"Debug: Saved search page HTML to {debug_file}")
                return []
            
            # Limit to requested number of products
            product_links = product_links[:max_products]
            self.logger.info(f"Found {len(product_links)} product links")
            
            # Scrape each product
            scraped_products = []
            for i, product_url in enumerate(product_links, 1):
                try:
                    self.logger.info(f"Scraping product {i}/{len(product_links)}: {product_url}")
                    
                    product_data = self._scrape_product_details(product_url, review_count)
                    
                    # Convert to list format for CSV compatibility
                    product_row = [
                        product_data['product_id'],
                        product_data['product_title'],
                        product_data['rating'],
                        product_data['total_reviews'],
                        product_data['price'],
                        product_data['top_reviews']
                    ]
                    
                    scraped_products.append(product_row)
                    
                    # Add delay between requests to be respectful
                    if i < len(product_links):
                        time.sleep(2)
                        
                except Exception as e:
                    self.logger.error(f"Failed to scrape product {i}: {str(e)}")
                    continue
            
            self.logger.info(f"Successfully scraped {len(scraped_products)} products")
            return scraped_products
            
        except Exception as e:
            self.logger.error(f"Error in scrape_flipkart_products: {str(e)}")
            raise ProductAssistantException(f"Failed to scrape Flipkart products: {str(e)}", sys)
    
    def save_to_csv(self, product_data: List[List[str]], filename: str) -> None:
        """
        Save scraped product data to CSV file
        
        Args:
            product_data: List of product data rows
            filename: Output CSV filename
        """
        try:
            filepath = os.path.join(self.data_dir, os.path.basename(filename))
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile, quoting=csv.QUOTE_MINIMAL)
                
                # Write header
                writer.writerow([
                    'product_id',
                    'product_title', 
                    'rating',
                    'total_reviews',
                    'price',
                    'top_reviews'
                ])
                
                # Write data rows
                writer.writerows(product_data)
            
            self.logger.info(f"Successfully saved {len(product_data)} products to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving CSV: {str(e)}")
            raise ProductAssistantException(f"Failed to save CSV file: {str(e)}", sys)


if __name__ == "__main__":
    # Test the scraper
    scraper = FlipkartScraper()
    
    # Test scraping
    products = scraper.scrape_flipkart_products("laptop", max_products=2, review_count=3)
    
    if products:
        scraper.save_to_csv(products, "test_products.csv")
        print(f"Scraped {len(products)} products successfully!")
        
        for product in products:
            print(f"Product: {product[1][:50]}...")
            print(f"Price: {product[4]}")
            print(f"Rating: {product[2]}")
            print("-" * 50)
    else:
        print("No products found!")
