"""
Google Alerts Email Parser for Meridian Lead Finder
Parses Google Alerts emails via IMAP or exported .eml files
"""

import imaplib
import email
from email.header import decode_header
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import yaml
import logging
from pathlib import Path
from bs4 import BeautifulSoup
import html

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GoogleAlertsParser:
    """Parse Google Alerts emails for leads"""

    # Recommended Google Alert queries for real estate bookkeeping leads
    RECOMMENDED_ALERTS = [
        '"looking for bookkeeper" Minnesota',
        '"real estate accountant" recommendations',
        '"QuickBooks help" rental properties',
        '"need bookkeeper" landlord',
        '"CPA recommendations" real estate investor',
        '"accountant for" rental properties',
        '"bookkeeping help" property management',
        '"tax prep" rental income',
        '"behind on books" real estate',
        '"AppFolio" bookkeeper',
    ]

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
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
        """Compile all keywords for matching"""
        keywords = []
        keyword_config = self.config.get('keywords', {})
        keywords.extend(keyword_config.get('primary', [
            'bookkeeping', 'accountant', 'CPA', 'QuickBooks', 'behind on books',
            'tax prep', 'messy financials', 'need help with numbers'
        ]))
        keywords.extend(keyword_config.get('software', [
            'AppFolio', 'Buildium', 'Rent Manager', 'Stessa'
        ]))
        return list(set(keywords))

    def _matches_keywords(self, text: str) -> List[str]:
        """Check if text matches any keywords"""
        if not text:
            return []
        text_lower = text.lower()
        return [kw for kw in self.keywords if kw.lower() in text_lower]

    def connect_imap(self, server: str, email_address: str, password: str,
                     port: int = 993) -> Optional[imaplib.IMAP4_SSL]:
        """
        Connect to IMAP server

        Args:
            server: IMAP server (e.g., 'imap.gmail.com')
            email_address: Email address
            password: App password (for Gmail, use App Password, not regular password)
            port: IMAP port (default 993 for SSL)

        Returns:
            IMAP connection or None if failed
        """
        try:
            mail = imaplib.IMAP4_SSL(server, port)
            mail.login(email_address, password)
            logger.info(f"Connected to IMAP server: {server}")
            return mail
        except Exception as e:
            logger.error(f"Failed to connect to IMAP: {e}")
            return None

    def fetch_google_alerts(self, mail: imaplib.IMAP4_SSL,
                            folder: str = "INBOX",
                            since_days: int = 7) -> List[Dict[str, Any]]:
        """
        Fetch and parse Google Alerts emails

        Args:
            mail: IMAP connection
            folder: Folder to search (default INBOX)
            since_days: Only fetch emails from last N days

        Returns:
            List of lead data dicts
        """
        leads = []

        try:
            mail.select(folder)

            # Search for Google Alerts emails
            since_date = (datetime.now() - timedelta(days=since_days)).strftime("%d-%b-%Y")
            search_criteria = f'(FROM "googlealerts-noreply@google.com" SINCE {since_date})'

            status, messages = mail.search(None, search_criteria)

            if status != 'OK':
                logger.warning(f"No Google Alerts emails found")
                return []

            email_ids = messages[0].split()
            logger.info(f"Found {len(email_ids)} Google Alerts emails")

            for email_id in email_ids:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                if status != 'OK':
                    continue

                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        alert_leads = self._parse_google_alert_email(msg)
                        leads.extend(alert_leads)

        except Exception as e:
            logger.error(f"Error fetching emails: {e}")

        return leads

    def _parse_google_alert_email(self, msg: email.message.Message) -> List[Dict[str, Any]]:
        """Parse a single Google Alert email"""
        leads = []

        try:
            # Get subject
            subject = self._decode_header(msg.get('Subject', ''))

            # Get date
            date_str = msg.get('Date', '')
            email_date = self._parse_email_date(date_str)

            # Get body
            body = self._get_email_body(msg)

            if not body:
                return []

            # Parse alert results
            alert_items = self._extract_alert_items(body)

            for item in alert_items:
                matched = self._matches_keywords(item['title'] + ' ' + item['snippet'])
                if matched:
                    lead_data = self._create_lead_from_alert(item, subject, email_date, matched)
                    leads.append(lead_data)

        except Exception as e:
            logger.warning(f"Error parsing alert email: {e}")

        return leads

    def _decode_header(self, header_value: str) -> str:
        """Decode email header"""
        if not header_value:
            return ''
        decoded = decode_header(header_value)
        result = []
        for part, charset in decoded:
            if isinstance(part, bytes):
                charset = charset or 'utf-8'
                try:
                    result.append(part.decode(charset))
                except:
                    result.append(part.decode('utf-8', errors='replace'))
            else:
                result.append(part)
        return ' '.join(result)

    def _parse_email_date(self, date_str: str) -> datetime:
        """Parse email date string"""
        if not date_str:
            return datetime.utcnow()

        # Try common formats
        formats = [
            '%a, %d %b %Y %H:%M:%S %z',
            '%d %b %Y %H:%M:%S %z',
            '%a, %d %b %Y %H:%M:%S',
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue

        return datetime.utcnow()

    def _get_email_body(self, msg: email.message.Message) -> str:
        """Extract email body (prefer HTML)"""
        body = ''

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == 'text/html':
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        body = payload.decode(charset, errors='replace')
                        break
                elif content_type == 'text/plain' and not body:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        body = payload.decode(charset, errors='replace')
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                body = payload.decode(charset, errors='replace')

        return body

    def _extract_alert_items(self, html_content: str) -> List[Dict[str, Any]]:
        """Extract individual alert items from Google Alert email HTML"""
        items = []

        try:
            soup = BeautifulSoup(html_content, 'html.parser')

            # Google Alerts typically have items in table cells or divs
            # Look for links with descriptions

            # Method 1: Find all links that look like article links
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')

                # Skip Google's tracking links and internal links
                if 'google.com/url' in href:
                    # Extract actual URL from Google redirect
                    match = re.search(r'url=([^&]+)', href)
                    if match:
                        from urllib.parse import unquote
                        href = unquote(match.group(1))

                if not href or 'google.com' in href:
                    continue

                title = link.get_text(strip=True)
                if not title or len(title) < 10:
                    continue

                # Get surrounding text as snippet
                parent = link.parent
                snippet = ''
                if parent:
                    snippet = parent.get_text(strip=True)
                    # Remove title from snippet
                    snippet = snippet.replace(title, '').strip()[:500]

                items.append({
                    'title': title,
                    'url': href,
                    'snippet': snippet,
                    'source': self._extract_domain(href)
                })

            # Remove duplicates
            seen_urls = set()
            unique_items = []
            for item in items:
                if item['url'] not in seen_urls:
                    seen_urls.add(item['url'])
                    unique_items.append(item)

            return unique_items

        except Exception as e:
            logger.warning(f"Error extracting alert items: {e}")
            return []

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return 'unknown'

    def _create_lead_from_alert(self, item: Dict[str, Any], alert_subject: str,
                                 email_date: datetime, matched_keywords: List[str]) -> Dict[str, Any]:
        """Create a lead data dict from an alert item"""
        text = f"{item['title']} {item['snippet']}"

        location_info = self._extract_location(text)
        portfolio_info = self._extract_portfolio_size(text)

        return {
            'name': None,
            'platform': 'google_alerts',
            'platform_username': item['source'],
            'post_url': item['url'],
            'post_content': f"{item['title']}\n\n{item['snippet']}",
            'post_date': email_date,
            'keyword_matched': ', '.join(matched_keywords[:5]),
            'subreddit': alert_subject,  # Store alert query in subreddit field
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

    def _extract_location(self, text: str) -> Dict[str, Any]:
        """Extract location from text"""
        info = {'location': None, 'is_minnesota': False, 'is_midwest': False}
        if not text:
            return info

        text_lower = text.lower()

        mn_patterns = ['minnesota', 'minneapolis', 'st. paul', 'twin cities', 'mn']
        for pattern in mn_patterns:
            if pattern in text_lower:
                info['location'] = 'Minnesota'
                info['is_minnesota'] = True
                info['is_midwest'] = True
                return info

        midwest = ['wisconsin', 'iowa', 'illinois', 'michigan', 'ohio', 'indiana']
        for state in midwest:
            if state in text_lower:
                info['location'] = state.title()
                info['is_midwest'] = True
                return info

        return info

    def _extract_portfolio_size(self, text: str) -> Dict[str, Any]:
        """Extract portfolio size from text"""
        info = {'portfolio_size_estimate': None, 'units_mentioned': None}
        if not text:
            return info

        patterns = [
            r'(\d+)\s*(?:units?|doors?|properties|rentals?)',
            r'(?:portfolio of|own|manage)\s*(\d+)',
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

    def parse_eml_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Parse a single .eml file

        Args:
            file_path: Path to .eml file

        Returns:
            List of lead data dicts
        """
        try:
            with open(file_path, 'rb') as f:
                msg = email.message_from_bytes(f.read())
            return self._parse_google_alert_email(msg)
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
            return []

    def parse_eml_directory(self, directory: str) -> List[Dict[str, Any]]:
        """
        Parse all .eml files in a directory

        Args:
            directory: Path to directory containing .eml files

        Returns:
            List of lead data dicts
        """
        leads = []
        dir_path = Path(directory)

        if not dir_path.exists():
            logger.error(f"Directory not found: {directory}")
            return []

        for eml_file in dir_path.glob('*.eml'):
            file_leads = self.parse_eml_file(str(eml_file))
            leads.extend(file_leads)

        # Remove duplicates
        seen_urls = set()
        unique_leads = []
        for lead in leads:
            url = lead.get('post_url')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_leads.append(lead)

        logger.info(f"Parsed {len(unique_leads)} unique leads from {directory}")
        return unique_leads

    def get_setup_instructions(self) -> str:
        """Return setup instructions for Google Alerts"""
        return """
Google Alerts Setup Instructions for Meridian Lead Finder
=========================================================

1. Go to https://www.google.com/alerts

2. Create the following alerts (one at a time):
   - "looking for bookkeeper" Minnesota
   - "real estate accountant" recommendations
   - "QuickBooks help" rental properties
   - "need bookkeeper" landlord
   - "CPA recommendations" real estate investor

3. For each alert, configure:
   - How often: As-it-happens (or daily digest)
   - Sources: Automatic
   - Language: English
   - Region: United States (or specific)
   - How many: All results
   - Deliver to: Your email address

4. To use with this system:
   Option A: IMAP (automatic)
   - For Gmail: Enable IMAP and create an App Password
   - Configure IMAP settings in the script

   Option B: Manual export
   - Forward alert emails to a folder
   - Export as .eml files
   - Use parse_eml_directory() function

5. Run the parser daily to catch new alerts
"""

    def get_demo_leads(self) -> List[Dict[str, Any]]:
        """Return demo leads for testing"""
        return [
            {
                'name': None,
                'platform': 'google_alerts',
                'platform_username': 'reddit.com',
                'post_url': 'https://www.reddit.com/r/demo/looking-for-bookkeeper',
                'post_content': 'Looking for bookkeeper in Minnesota area - I have 10 rental properties and need help getting organized before tax season.',
                'post_date': datetime.utcnow() - timedelta(hours=4),
                'keyword_matched': 'bookkeeper, tax',
                'subreddit': 'Google Alert - "looking for bookkeeper" Minnesota',
                'upvotes': 0,
                'replies': 0,
                'location': 'Minnesota',
                'is_minnesota': True,
                'is_midwest': True,
                'portfolio_size_estimate': 'medium',
                'units_mentioned': 10,
                'status': 'new',
                'date_found': datetime.utcnow()
            },
            {
                'name': None,
                'platform': 'google_alerts',
                'platform_username': 'biggerpockets.com',
                'post_url': 'https://www.biggerpockets.com/forums/demo/cpa-help',
                'post_content': 'Real estate accountant recommendations needed - My CPA retired and I need someone who understands rental property depreciation and 1031 exchanges.',
                'post_date': datetime.utcnow() - timedelta(hours=8),
                'keyword_matched': 'accountant, CPA',
                'subreddit': 'Google Alert - "real estate accountant" recommendations',
                'upvotes': 0,
                'replies': 0,
                'location': None,
                'is_minnesota': False,
                'is_midwest': False,
                'portfolio_size_estimate': None,
                'units_mentioned': None,
                'status': 'new',
                'date_found': datetime.utcnow()
            }
        ]


def main():
    """Test the Google Alerts parser"""
    parser = GoogleAlertsParser()

    print("Google Alerts Parser\n")
    print("=" * 50)

    # Print setup instructions
    print("\nRecommended Alert Queries:")
    for i, query in enumerate(parser.RECOMMENDED_ALERTS[:5], 1):
        print(f"  {i}. {query}")

    print("\n" + parser.get_setup_instructions())

    # Show demo leads
    print("\nDemo Leads:")
    leads = parser.get_demo_leads()
    for lead in leads:
        print(f"\n  Source: {lead['platform_username']}")
        print(f"  Alert: {lead['subreddit']}")
        print(f"  Content: {lead['post_content'][:80]}...")
        print(f"  Keywords: {lead['keyword_matched']}")


if __name__ == "__main__":
    main()
