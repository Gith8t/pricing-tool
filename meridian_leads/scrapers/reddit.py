"""
Reddit Lead Scraper for Meridian Lead Finder
Uses PRAW (Python Reddit API Wrapper)
"""

import praw
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import yaml
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedditScraper:
    """Scrape Reddit for real estate investor leads"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.reddit = self._init_reddit()
        self.keywords = self._compile_keywords()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)

    def _init_reddit(self) -> Optional[praw.Reddit]:
        """Initialize PRAW Reddit client"""
        reddit_config = self.config.get('api_keys', {}).get('reddit', {})

        if not reddit_config.get('client_id') or reddit_config.get('client_id') == 'YOUR_REDDIT_CLIENT_ID':
            logger.warning("Reddit API credentials not configured. Running in demo mode.")
            return None

        try:
            reddit = praw.Reddit(
                client_id=reddit_config['client_id'],
                client_secret=reddit_config['client_secret'],
                user_agent=reddit_config.get('user_agent', 'MeridianLeadFinder/1.0'),
                username=reddit_config.get('username'),
                password=reddit_config.get('password')
            )
            # Test connection
            reddit.user.me()
            logger.info("Successfully connected to Reddit API")
            return reddit
        except Exception as e:
            logger.error(f"Failed to initialize Reddit client: {e}")
            return None

    def _compile_keywords(self) -> List[str]:
        """Compile all keywords for searching"""
        keywords = []
        keyword_config = self.config.get('keywords', {})
        keywords.extend(keyword_config.get('primary', []))
        keywords.extend(keyword_config.get('software', []))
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
        midwest_states = self.config.get('scoring', {}).get('geography', {}).get('midwest_states', [])
        for state in midwest_states:
            if state.lower() in text_lower:
                location_info['location'] = state
                location_info['is_midwest'] = True
                return location_info

        # Try to extract any state mention
        state_abbrevs = ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID',
                         'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS',
                         'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK',
                         'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV',
                         'WI', 'WY']
        for abbrev in state_abbrevs:
            pattern = rf'\b{abbrev}\b'
            if re.search(pattern, text):
                location_info['location'] = abbrev
                if abbrev in ['MN', 'WI', 'IA', 'ND', 'SD', 'IL', 'MI', 'IN', 'OH']:
                    location_info['is_midwest'] = True
                if abbrev == 'MN':
                    location_info['is_minnesota'] = True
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

        # Look for specific number mentions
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

        # Look for size keywords
        if any(word in text.lower() for word in ['large portfolio', 'many properties', 'dozen', 'lots of']):
            info['portfolio_size_estimate'] = 'large'
        elif any(word in text.lower() for word in ['few properties', 'couple of', 'starting out']):
            info['portfolio_size_estimate'] = 'small'

        return info

    def _post_to_lead_data(self, post, subreddit_name: str, matched_keywords: List[str]) -> Dict[str, Any]:
        """Convert a Reddit post to lead data dict"""
        text = f"{post.title} {post.selftext}" if hasattr(post, 'selftext') else post.title

        location_info = self._extract_location(text)
        portfolio_info = self._extract_portfolio_size(text)

        post_date = datetime.fromtimestamp(post.created_utc) if hasattr(post, 'created_utc') else datetime.utcnow()

        return {
            'name': None,  # Reddit usernames are pseudonymous
            'platform': 'reddit',
            'platform_username': str(post.author) if post.author else 'deleted',
            'post_url': f"https://reddit.com{post.permalink}" if hasattr(post, 'permalink') else None,
            'post_content': text[:5000] if text else None,  # Limit content length
            'post_date': post_date,
            'keyword_matched': ', '.join(matched_keywords[:5]),  # Top 5 matched keywords
            'subreddit': subreddit_name,
            'upvotes': post.score if hasattr(post, 'score') else 0,
            'replies': post.num_comments if hasattr(post, 'num_comments') else 0,
            'location': location_info['location'],
            'is_minnesota': location_info['is_minnesota'],
            'is_midwest': location_info['is_midwest'],
            'portfolio_size_estimate': portfolio_info['portfolio_size_estimate'],
            'units_mentioned': portfolio_info['units_mentioned'],
            'status': 'new',
            'date_found': datetime.utcnow()
        }

    def _comment_to_lead_data(self, comment, subreddit_name: str, matched_keywords: List[str],
                               post_url: str) -> Dict[str, Any]:
        """Convert a Reddit comment to lead data dict"""
        text = comment.body if hasattr(comment, 'body') else ''

        location_info = self._extract_location(text)
        portfolio_info = self._extract_portfolio_size(text)

        comment_date = datetime.fromtimestamp(comment.created_utc) if hasattr(comment, 'created_utc') else datetime.utcnow()

        return {
            'name': None,
            'platform': 'reddit',
            'platform_username': str(comment.author) if comment.author else 'deleted',
            'post_url': f"https://reddit.com{comment.permalink}" if hasattr(comment, 'permalink') else post_url,
            'post_content': text[:5000] if text else None,
            'post_date': comment_date,
            'keyword_matched': ', '.join(matched_keywords[:5]),
            'subreddit': subreddit_name,
            'upvotes': comment.score if hasattr(comment, 'score') else 0,
            'replies': 0,
            'location': location_info['location'],
            'is_minnesota': location_info['is_minnesota'],
            'is_midwest': location_info['is_midwest'],
            'portfolio_size_estimate': portfolio_info['portfolio_size_estimate'],
            'units_mentioned': portfolio_info['units_mentioned'],
            'status': 'new',
            'date_found': datetime.utcnow()
        }

    def scrape_subreddit(self, subreddit_name: str, limit: int = 100,
                         time_filter: str = 'day', check_comments: bool = True) -> List[Dict[str, Any]]:
        """
        Scrape a single subreddit for leads

        Args:
            subreddit_name: Name of subreddit to scrape
            limit: Number of posts to check
            time_filter: 'hour', 'day', 'week', 'month', 'year', 'all'
            check_comments: Whether to also check comments

        Returns:
            List of lead data dicts
        """
        if not self.reddit:
            logger.warning("Reddit client not initialized. Cannot scrape.")
            return []

        leads = []
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            delay = self.config.get('scraping', {}).get('delay_between_requests', 2)

            # Get new and hot posts
            posts_checked = 0
            for post in subreddit.new(limit=limit):
                posts_checked += 1

                # Check if post matches keywords
                text = f"{post.title} {post.selftext}" if hasattr(post, 'selftext') else post.title
                matched = self._matches_keywords(text)

                if matched:
                    lead_data = self._post_to_lead_data(post, subreddit_name, matched)
                    leads.append(lead_data)
                    logger.info(f"Found lead in r/{subreddit_name}: {post.title[:50]}...")

                # Check comments if enabled
                if check_comments and matched:
                    time.sleep(delay)  # Rate limiting
                    try:
                        post.comments.replace_more(limit=0)
                        for comment in post.comments.list()[:20]:  # Check top 20 comments
                            if not comment.author or str(comment.author) == 'deleted':
                                continue
                            comment_text = comment.body if hasattr(comment, 'body') else ''
                            comment_matched = self._matches_keywords(comment_text)
                            if comment_matched:
                                lead_data = self._comment_to_lead_data(
                                    comment, subreddit_name, comment_matched,
                                    f"https://reddit.com{post.permalink}"
                                )
                                leads.append(lead_data)
                    except Exception as e:
                        logger.warning(f"Error checking comments: {e}")

                time.sleep(delay)  # Rate limiting between posts

            logger.info(f"Scraped r/{subreddit_name}: checked {posts_checked} posts, found {len(leads)} leads")

        except Exception as e:
            logger.error(f"Error scraping r/{subreddit_name}: {e}")

        return leads

    def scrape_all_subreddits(self, since_hours: int = 24) -> List[Dict[str, Any]]:
        """
        Scrape all configured subreddits

        Args:
            since_hours: Only consider posts from the last N hours

        Returns:
            List of all lead data dicts found
        """
        if not self.reddit:
            logger.warning("Reddit client not initialized. Returning demo data.")
            return self._get_demo_leads()

        all_leads = []
        subreddits = self.config.get('platforms', {}).get('reddit', {}).get('subreddits', [])
        posts_per_sub = self.config.get('platforms', {}).get('reddit', {}).get('posts_per_subreddit', 100)
        check_comments = self.config.get('platforms', {}).get('reddit', {}).get('check_comments', True)

        for subreddit_name in subreddits:
            logger.info(f"Scraping r/{subreddit_name}...")
            leads = self.scrape_subreddit(
                subreddit_name,
                limit=posts_per_sub,
                check_comments=check_comments
            )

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
            elif not url:
                unique_leads.append(lead)

        logger.info(f"Total unique leads found: {len(unique_leads)}")
        return unique_leads

    def search_reddit(self, query: str, subreddit: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search Reddit for specific terms

        Args:
            query: Search query
            subreddit: Specific subreddit to search (optional)
            limit: Number of results to return

        Returns:
            List of lead data dicts
        """
        if not self.reddit:
            return []

        leads = []
        try:
            if subreddit:
                search_target = self.reddit.subreddit(subreddit)
            else:
                search_target = self.reddit.subreddit('all')

            for post in search_target.search(query, limit=limit, sort='new'):
                text = f"{post.title} {post.selftext}" if hasattr(post, 'selftext') else post.title
                matched = self._matches_keywords(text)
                if matched:
                    lead_data = self._post_to_lead_data(
                        post,
                        post.subreddit.display_name if hasattr(post, 'subreddit') else 'unknown',
                        matched
                    )
                    leads.append(lead_data)

        except Exception as e:
            logger.error(f"Error searching Reddit: {e}")

        return leads

    def _get_demo_leads(self) -> List[Dict[str, Any]]:
        """Return demo leads when API is not configured"""
        logger.info("Returning demo leads for testing")
        return [
            {
                'name': None,
                'platform': 'reddit',
                'platform_username': 'demo_landlord_1',
                'post_url': 'https://reddit.com/r/landlords/comments/demo1',
                'post_content': "Help! I'm behind on my bookkeeping for my 8 rental properties. I've been doing it myself but it's getting out of hand. Looking for QuickBooks help or maybe a bookkeeper recommendation.",
                'post_date': datetime.utcnow() - timedelta(hours=2),
                'keyword_matched': 'bookkeeping, QuickBooks, behind',
                'subreddit': 'landlords',
                'upvotes': 15,
                'replies': 8,
                'location': 'Minnesota',
                'is_minnesota': True,
                'is_midwest': True,
                'portfolio_size_estimate': 'medium',
                'units_mentioned': 8,
                'status': 'new',
                'date_found': datetime.utcnow()
            },
            {
                'name': None,
                'platform': 'reddit',
                'platform_username': 'demo_investor_2',
                'post_url': 'https://reddit.com/r/realestateinvesting/comments/demo2',
                'post_content': "Tax season is coming and my books are a disaster. I have 12 units and AppFolio but nothing syncs to my accountant's software. Need recommendations for real estate bookkeeper.",
                'post_date': datetime.utcnow() - timedelta(hours=5),
                'keyword_matched': 'bookkeeping, AppFolio, tax, disaster',
                'subreddit': 'realestateinvesting',
                'upvotes': 23,
                'replies': 12,
                'location': 'Wisconsin',
                'is_minnesota': False,
                'is_midwest': True,
                'portfolio_size_estimate': 'large',
                'units_mentioned': 12,
                'status': 'new',
                'date_found': datetime.utcnow()
            },
            {
                'name': None,
                'platform': 'reddit',
                'platform_username': 'demo_newbie_3',
                'post_url': 'https://reddit.com/r/smallbusiness/comments/demo3',
                'post_content': "Just acquired my 5th rental property. My wife has been doing the books but we're both spending weekends on QuickBooks. Time to hire a bookkeeper. Anyone have recommendations?",
                'post_date': datetime.utcnow() - timedelta(hours=8),
                'keyword_matched': 'bookkeeping, QuickBooks, spending weekends',
                'subreddit': 'smallbusiness',
                'upvotes': 8,
                'replies': 5,
                'location': None,
                'is_minnesota': False,
                'is_midwest': False,
                'portfolio_size_estimate': 'medium',
                'units_mentioned': 5,
                'status': 'new',
                'date_found': datetime.utcnow()
            }
        ]


def main():
    """Test the Reddit scraper"""
    scraper = RedditScraper()
    leads = scraper.scrape_all_subreddits(since_hours=24)

    print(f"\nFound {len(leads)} leads:\n")
    for lead in leads[:5]:  # Show first 5
        print(f"  User: {lead['platform_username']}")
        print(f"  Subreddit: r/{lead['subreddit']}")
        print(f"  Keywords: {lead['keyword_matched']}")
        print(f"  Content: {lead['post_content'][:100]}...")
        print(f"  Upvotes: {lead['upvotes']}, Replies: {lead['replies']}")
        print()


if __name__ == "__main__":
    main()
