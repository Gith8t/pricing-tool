"""
BiggerPockets Forum Scraper for Meridian Lead Finder
Uses web scraping (requests + BeautifulSoup)
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import yaml
import time
import logging
from urllib.parse import urljoin, urlparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BiggerPocketsScraper:
    """Scrape BiggerPockets forums for real estate investor leads"""

    BASE_URL = "https://www.biggerpockets.com"

    # Forum URL mappings
    FORUM_URLS = {
        "Tax, Legal Issues, Pair & Contracts": "/forums/51-tax-legal-issues-pair-contracts",
        "Property Management": "/forums/52-property-management",
        "Real Estate Rookie": "/forums/311-real-estate-rookie",
        "General Real Estate Investing": "/forums/48-general-real-estate-investing",
        "Real Estate Deal Analysis and Advice": "/forums/88-real-estate-deal-analysis-advice",
        "Starting Out": "/forums/223-starting-out",
    }

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.config.get('scraping', {}).get('user_agent',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        })
        self.keywords = self._compile_keywords()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _compile_keywords(self) -> List[str]:
        """Compile all keywords for searching"""
        keywords = []
        keyword_config = self.config.get('keywords', {})
        keywords.extend(keyword_config.get('primary', [
            'bookkeeping', 'accountant', 'CPA', 'QuickBooks', 'behind on books',
            'tax prep', 'messy financials', 'need help with numbers',
            'recommendations for bookkeeper'
        ]))
        keywords.extend(keyword_config.get('software', [
            'AppFolio', 'Buildium', 'Rent Manager', 'Stessa'
        ]))
        keywords.extend(keyword_config.get('pain_points', []))
        return list(set(keywords))

    def _matches_keywords(self, text: str) -> List[str]:
        """Check if text matches any keywords, return matched keywords"""
        if not text:
            return []
        text_lower = text.lower()
        matched = []
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                matched.append(keyword)
        return matched

    def _extract_location(self, text: str) -> Dict[str, Any]:
        """Extract location information from text"""
        location_info = {
            'location': None,
            'is_minnesota': False,
            'is_midwest': False
        }

        if not text:
            return location_info

        text_lower = text.lower()

        # Check for Minnesota
        mn_patterns = ['minnesota', 'minneapolis', 'st. paul', 'saint paul', 'twin cities',
                       'brooklyn park', 'duluth', 'rochester mn', 'bloomington mn']
        for pattern in mn_patterns:
            if pattern in text_lower:
                location_info['location'] = 'Minnesota'
                location_info['is_minnesota'] = True
                location_info['is_midwest'] = True
                return location_info

        # Check for other Midwest states
        midwest_states = self.config.get('scoring', {}).get('geography', {}).get('midwest_states', [
            'Minnesota', 'Wisconsin', 'Iowa', 'North Dakota', 'South Dakota',
            'Illinois', 'Michigan', 'Indiana', 'Ohio'
        ])
        for state in midwest_states:
            if state.lower() in text_lower:
                location_info['location'] = state
                location_info['is_midwest'] = True
                return location_info

        return location_info

    def _extract_portfolio_size(self, text: str) -> Dict[str, Any]:
        """Extract portfolio size from text"""
        info = {
            'portfolio_size_estimate': None,
            'units_mentioned': None
        }

        if not text:
            return info

        patterns = [
            r'(\d+)\s*(?:units?|doors?|properties|rentals?|sfr|sfh|multifamily)',
            r'(?:have|own|manage|portfolio of)\s*(\d+)',
            r'(\d+)\s*(?:plex|unit building)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    units = int(match.group(1))
                    info['units_mentioned'] = units
                    if units <= 4:
                        info['portfolio_size_estimate'] = 'small'
                    elif units <= 10:
                        info['portfolio_size_estimate'] = 'medium'
                    else:
                        info['portfolio_size_estimate'] = 'large'
                    return info
                except ValueError:
                    pass

        return info

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string from BP"""
        if not date_str:
            return None

        date_str = date_str.strip().lower()

        # Handle relative dates
        if 'minute' in date_str or 'hour' in date_str:
            return datetime.utcnow()
        elif 'day' in date_str:
            match = re.search(r'(\d+)\s*day', date_str)
            if match:
                days = int(match.group(1))
                return datetime.utcnow() - timedelta(days=days)
            return datetime.utcnow() - timedelta(days=1)
        elif 'week' in date_str:
            match = re.search(r'(\d+)\s*week', date_str)
            if match:
                weeks = int(match.group(1))
                return datetime.utcnow() - timedelta(weeks=weeks)
            return datetime.utcnow() - timedelta(weeks=1)

        # Try parsing absolute dates
        date_formats = [
            '%B %d, %Y',  # January 15, 2024
            '%b %d, %Y',  # Jan 15, 2024
            '%m/%d/%Y',   # 01/15/2024
            '%Y-%m-%d',   # 2024-01-15
        ]

        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        return None

    def _get_forum_url(self, forum_name: str) -> str:
        """Get the URL for a forum"""
        if forum_name in self.FORUM_URLS:
            return self.BASE_URL + self.FORUM_URLS[forum_name]
        # Try to find partial match
        for name, url in self.FORUM_URLS.items():
            if forum_name.lower() in name.lower():
                return self.BASE_URL + url
        return None

    def scrape_forum(self, forum_name: str, pages: int = 5) -> List[Dict[str, Any]]:
        """
        Scrape a single forum for leads

        Args:
            forum_name: Name of the forum to scrape
            pages: Number of pages to scrape

        Returns:
            List of lead data dicts
        """
        forum_url = self._get_forum_url(forum_name)
        if not forum_url:
            logger.warning(f"Unknown forum: {forum_name}")
            return []

        leads = []
        delay = self.config.get('scraping', {}).get('delay_between_requests', 2)

        for page in range(1, pages + 1):
            page_url = f"{forum_url}?page={page}" if page > 1 else forum_url
            logger.info(f"Scraping {forum_name} page {page}...")

            try:
                response = self.session.get(page_url, timeout=30)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, 'html.parser')

                # Find forum topic rows
                topics = soup.find_all('div', class_='forums-topic-row') or \
                         soup.find_all('tr', class_='topic-row') or \
                         soup.find_all('article', class_='topic')

                if not topics:
                    # Try alternative selectors
                    topics = soup.find_all('div', {'data-testid': 'forum-topic'}) or \
                             soup.select('.topic-list .topic')

                for topic in topics:
                    lead_data = self._parse_topic(topic, forum_name)
                    if lead_data:
                        leads.append(lead_data)

                time.sleep(delay)

            except requests.RequestException as e:
                logger.error(f"Error fetching {page_url}: {e}")
                continue

        logger.info(f"Found {len(leads)} leads in {forum_name}")
        return leads

    def _parse_topic(self, topic_element, forum_name: str) -> Optional[Dict[str, Any]]:
        """Parse a topic element to extract lead data"""
        try:
            # Extract title
            title_elem = topic_element.find('a', class_='topic-title') or \
                         topic_element.find('h3') or \
                         topic_element.find('a', href=re.compile(r'/forums/'))
            if not title_elem:
                return None

            title = title_elem.get_text(strip=True)
            post_url = title_elem.get('href', '')
            if post_url and not post_url.startswith('http'):
                post_url = urljoin(self.BASE_URL, post_url)

            # Check if title matches keywords
            matched_keywords = self._matches_keywords(title)
            if not matched_keywords:
                return None

            # Extract author/username
            author_elem = topic_element.find('a', class_='author') or \
                          topic_element.find('span', class_='author') or \
                          topic_element.find('a', href=re.compile(r'/users/'))
            username = author_elem.get_text(strip=True) if author_elem else 'unknown'

            # Extract date
            date_elem = topic_element.find('time') or \
                        topic_element.find('span', class_='date') or \
                        topic_element.find('span', class_='time-ago')
            date_str = date_elem.get('datetime') or date_elem.get_text(strip=True) if date_elem else None
            post_date = self._parse_date(date_str) if date_str else datetime.utcnow()

            # Extract reply count
            replies_elem = topic_element.find('span', class_='replies') or \
                           topic_element.find('td', class_='replies')
            replies = 0
            if replies_elem:
                try:
                    replies = int(re.search(r'\d+', replies_elem.get_text()).group())
                except (AttributeError, ValueError):
                    pass

            location_info = self._extract_location(title)
            portfolio_info = self._extract_portfolio_size(title)

            return {
                'name': username if username != 'unknown' else None,
                'platform': 'biggerpockets',
                'platform_username': username,
                'post_url': post_url,
                'post_content': title,  # Will be enhanced with full content if needed
                'post_date': post_date,
                'keyword_matched': ', '.join(matched_keywords[:5]),
                'subreddit': forum_name,  # Using subreddit field for forum name
                'upvotes': 0,  # BP doesn't have upvotes
                'replies': replies,
                'location': location_info['location'],
                'is_minnesota': location_info['is_minnesota'],
                'is_midwest': location_info['is_midwest'],
                'portfolio_size_estimate': portfolio_info['portfolio_size_estimate'],
                'units_mentioned': portfolio_info['units_mentioned'],
                'status': 'new',
                'date_found': datetime.utcnow()
            }

        except Exception as e:
            logger.warning(f"Error parsing topic: {e}")
            return None

    def get_topic_content(self, topic_url: str) -> Optional[str]:
        """Fetch full content of a topic"""
        try:
            delay = self.config.get('scraping', {}).get('delay_between_requests', 2)
            time.sleep(delay)

            response = self.session.get(topic_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Find the main post content
            content_elem = soup.find('div', class_='post-content') or \
                           soup.find('div', class_='post-body') or \
                           soup.find('article', class_='post')

            if content_elem:
                return content_elem.get_text(strip=True)[:5000]

            return None

        except Exception as e:
            logger.warning(f"Error fetching topic content: {e}")
            return None

    def scrape_all_forums(self, since_hours: int = 24) -> List[Dict[str, Any]]:
        """
        Scrape all configured forums

        Args:
            since_hours: Only consider posts from the last N hours

        Returns:
            List of all lead data dicts found
        """
        all_leads = []
        forums = self.config.get('platforms', {}).get('biggerpockets', {}).get('forums', [
            "Tax, Legal Issues, Pair & Contracts",
            "Property Management",
            "Real Estate Rookie"
        ])
        pages_per_forum = self.config.get('platforms', {}).get('biggerpockets', {}).get('pages_per_forum', 5)

        for forum_name in forums:
            logger.info(f"Scraping BiggerPockets forum: {forum_name}...")
            leads = self.scrape_forum(forum_name, pages=pages_per_forum)

            # Filter by time
            cutoff = datetime.utcnow() - timedelta(hours=since_hours)
            leads = [l for l in leads if l.get('post_date', datetime.utcnow()) >= cutoff]

            all_leads.extend(leads)

        # Remove duplicates by post_url
        seen_urls = set()
        unique_leads = []
        for lead in all_leads:
            url = lead.get('post_url')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_leads.append(lead)

        logger.info(f"Total unique BiggerPockets leads found: {len(unique_leads)}")
        return unique_leads

    def search_forums(self, query: str) -> List[Dict[str, Any]]:
        """
        Search BiggerPockets forums for specific terms

        Args:
            query: Search query

        Returns:
            List of lead data dicts
        """
        search_url = f"{self.BASE_URL}/search?q={query}&type=forums"
        leads = []

        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Find search results
            results = soup.find_all('div', class_='search-result') or \
                      soup.find_all('article', class_='search-result')

            for result in results[:20]:  # Limit to 20 results
                lead_data = self._parse_search_result(result)
                if lead_data:
                    leads.append(lead_data)

        except Exception as e:
            logger.error(f"Error searching BiggerPockets: {e}")

        return leads

    def _parse_search_result(self, result_element) -> Optional[Dict[str, Any]]:
        """Parse a search result element"""
        try:
            title_elem = result_element.find('a')
            if not title_elem:
                return None

            title = title_elem.get_text(strip=True)
            post_url = title_elem.get('href', '')
            if post_url and not post_url.startswith('http'):
                post_url = urljoin(self.BASE_URL, post_url)

            matched_keywords = self._matches_keywords(title)
            if not matched_keywords:
                return None

            location_info = self._extract_location(title)
            portfolio_info = self._extract_portfolio_size(title)

            return {
                'name': None,
                'platform': 'biggerpockets',
                'platform_username': 'search_result',
                'post_url': post_url,
                'post_content': title,
                'post_date': datetime.utcnow(),
                'keyword_matched': ', '.join(matched_keywords[:5]),
                'subreddit': 'search',
                'upvotes': 0,
                'replies': 0,
                'location': location_info['location'],
                'is_minnesota': location_info['is_minnesota'],
                'is_midwest': location_info['is_midwest'],
                'portfolio_size_estimate': portfolio_info['portfolio_size_estimate'],
                'units_mentioned': portfolio_info['units_mentioned'],
                'status': 'new',
                'date_found': datetime.utcnow()
            }

        except Exception as e:
            logger.warning(f"Error parsing search result: {e}")
            return None

    def get_demo_leads(self) -> List[Dict[str, Any]]:
        """Return demo leads for testing"""
        return [
            {
                'name': 'BP_User_Demo1',
                'platform': 'biggerpockets',
                'platform_username': 'landlord_mike_123',
                'post_url': 'https://www.biggerpockets.com/forums/demo/topics/1',
                'post_content': "Need help with bookkeeping for my 15 unit portfolio. I've been using QuickBooks but it's a mess. Anyone have a recommendation for a real estate-focused accountant?",
                'post_date': datetime.utcnow() - timedelta(hours=3),
                'keyword_matched': 'bookkeeping, QuickBooks, accountant, mess',
                'subreddit': 'Property Management',
                'upvotes': 0,
                'replies': 12,
                'location': 'Minnesota',
                'is_minnesota': True,
                'is_midwest': True,
                'portfolio_size_estimate': 'large',
                'units_mentioned': 15,
                'status': 'new',
                'date_found': datetime.utcnow()
            },
            {
                'name': 'BP_User_Demo2',
                'platform': 'biggerpockets',
                'platform_username': 'real_estate_rookie_jane',
                'post_url': 'https://www.biggerpockets.com/forums/demo/topics/2',
                'post_content': "Tax season panic! I have 6 rental properties and my CPA dropped me. Looking for a new accountant who understands real estate. Located in Wisconsin.",
                'post_date': datetime.utcnow() - timedelta(hours=6),
                'keyword_matched': 'tax, CPA, accountant',
                'subreddit': 'Tax, Legal Issues, Pair & Contracts',
                'upvotes': 0,
                'replies': 8,
                'location': 'Wisconsin',
                'is_minnesota': False,
                'is_midwest': True,
                'portfolio_size_estimate': 'medium',
                'units_mentioned': 6,
                'status': 'new',
                'date_found': datetime.utcnow()
            }
        ]


def main():
    """Test the BiggerPockets scraper"""
    scraper = BiggerPocketsScraper()

    # For demo/testing without actual scraping
    print("BiggerPockets Scraper Demo\n")
    leads = scraper.get_demo_leads()

    print(f"Found {len(leads)} demo leads:\n")
    for lead in leads:
        print(f"  User: {lead['platform_username']}")
        print(f"  Forum: {lead['subreddit']}")
        print(f"  Keywords: {lead['keyword_matched']}")
        print(f"  Content: {lead['post_content'][:100]}...")
        print(f"  Location: {lead['location']}")
        print()


if __name__ == "__main__":
    main()
