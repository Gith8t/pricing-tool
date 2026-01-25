"""
Pain Point Classifier for Meridian Lead Finder
Categorizes leads by primary pain point using keyword matching and simple NLP
"""

import re
from typing import List, Dict, Any, Tuple, Optional
import yaml
import logging
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PainPointClassifier:
    """Classify leads by pain point category"""

    # Default pain point definitions
    DEFAULT_PAIN_POINTS = {
        'mess': {
            'keywords': [
                'behind', 'disaster', 'cleanup', 'clean up', 'catch up', 'catching up',
                'years of receipts', 'messy', 'unorganized', 'disorganized', 'chaos',
                'pile of', 'shoebox', 'box of receipts', 'haven\'t touched',
                'months behind', 'years behind', 'backlog', 'nightmare',
                'out of control', 'total mess', 'complete disaster'
            ],
            'weight': 1.0,
            'description': 'Books are a mess, need cleanup/catch-up'
        },
        'scaling': {
            'keywords': [
                'outgrew', 'outgrown', 'too many properties', 'can\'t keep up',
                'growing portfolio', 'expanding', 'adding properties', 'just bought',
                'just acquired', 'new properties', 'scaling up', 'growth',
                'more doors', 'portfolio growing', 'getting bigger',
                'doubling', 'tripling', 'rapid growth'
            ],
            'weight': 1.2,
            'description': 'Outgrowing current bookkeeping capacity'
        },
        'software': {
            'keywords': [
                'quickbooks', 'appfolio', 'integration', 'sync', 'syncing',
                'buildium', 'stessa', 'software', 'not working', 'won\'t connect',
                'import', 'export', 'automation', 'rent manager', 'propertyware',
                'yardi', 'xero', 'freshbooks', 'wave', 'bank feed',
                'reconciliation', 'doesn\'t match', 'duplicate entries'
            ],
            'weight': 1.0,
            'description': 'Software/integration issues'
        },
        'tax_panic': {
            'keywords': [
                'tax season', 'cpa needs', 'deadline', 'extension', 'april',
                'filing', '1099', 'schedule e', 'tax time', 'year-end',
                'w-2', 'k-1', 'tax return', 'irs deadline', 'quarterly',
                'estimated taxes', 'tax prep', 'tax preparation',
                'accountant needs', 'before taxes'
            ],
            'weight': 1.3,
            'description': 'Tax season urgency'
        },
        'firing': {
            'keywords': [
                'cpa dropped me', 'accountant retired', 'looking for new',
                'fired my', 'let go of', 'replacing', 'new accountant',
                'new bookkeeper', 'switching', 'changing', 'left me',
                'dropped as client', 'no longer', 'moved away',
                'not taking clients', 'retiring', 'closed practice'
            ],
            'weight': 1.1,
            'description': 'Lost/firing current accountant'
        },
        'diy_tired': {
            'keywords': [
                'doing it myself', 'spouse does books', 'spending weekends',
                'wife handles', 'husband does', 'tired of', 'hate doing',
                'diy', 'do it myself', 'self-managed', 'myself',
                'taking too much time', 'hours every month', 'every weekend',
                'burn out', 'burned out', 'exhausted', 'over it'
            ],
            'weight': 0.9,
            'description': 'Tired of DIY bookkeeping'
        },
        'compliance': {
            'keywords': [
                'irs letter', 'audit', 'penalty', 'penalties', 'notices',
                'cp2000', 'compliance', 'back taxes', 'irs notice',
                'tax problem', 'owe irs', 'owe taxes', 'lien',
                'levy', 'garnishment', 'underreported', 'unreported'
            ],
            'weight': 1.4,
            'description': 'IRS/compliance issues'
        }
    }

    # Negative indicators (might not be a good lead)
    NEGATIVE_INDICATORS = {
        'competitor': [
            'i am a bookkeeper', 'i\'m a bookkeeper', 'bookkeeper here',
            'i am an accountant', 'i\'m an accountant', 'cpa here',
            'our firm', 'my practice', 'i offer', 'we provide',
            'hiring for', 'job posting', 'looking to hire'
        ],
        'low_intent': [
            'just curious', 'hypothetically', 'thinking about',
            'someday', 'maybe later', 'not yet', 'considering'
        ]
    }

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.pain_points = self._init_pain_points()
        self.negative_indicators = self.NEGATIVE_INDICATORS

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _init_pain_points(self) -> Dict[str, Dict[str, Any]]:
        """Initialize pain points from config or defaults"""
        config_pain_points = self.config.get('pain_points', {})

        # Merge with defaults
        pain_points = dict(self.DEFAULT_PAIN_POINTS)
        for category, settings in config_pain_points.items():
            if category in pain_points:
                # Update keywords
                if 'keywords' in settings:
                    pain_points[category]['keywords'] = settings['keywords']
                if 'weight' in settings:
                    pain_points[category]['weight'] = settings['weight']
            else:
                pain_points[category] = settings

        return pain_points

    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for matching"""
        if not text:
            return ''
        # Lowercase and normalize whitespace
        text = text.lower()
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep apostrophes
        text = re.sub(r'[^\w\s\'-]', ' ', text)
        return text.strip()

    def _count_keyword_matches(self, text: str, keywords: List[str]) -> Tuple[int, List[str]]:
        """Count keyword matches and return matched keywords"""
        matches = []
        text_lower = text.lower()

        for keyword in keywords:
            keyword_lower = keyword.lower()
            # Use word boundary matching for single words
            if ' ' not in keyword_lower:
                pattern = rf'\b{re.escape(keyword_lower)}\b'
                if re.search(pattern, text_lower):
                    matches.append(keyword)
            else:
                # For phrases, use simple substring matching
                if keyword_lower in text_lower:
                    matches.append(keyword)

        return len(matches), matches

    def classify(self, text: str, return_details: bool = False) -> Dict[str, Any]:
        """
        Classify text by pain point

        Args:
            text: Text content to classify
            return_details: If True, return detailed matching info

        Returns:
            Dict with primary category, all categories, and scores
        """
        if not text:
            return {
                'primary_category': 'unknown',
                'categories': [],
                'scores': {},
                'matched_keywords': {},
                'is_negative': False,
                'negative_reasons': []
            }

        processed_text = self._preprocess_text(text)

        # Check for negative indicators first
        negative_matches = []
        for neg_type, indicators in self.negative_indicators.items():
            count, matched = self._count_keyword_matches(processed_text, indicators)
            if count > 0:
                negative_matches.extend([(neg_type, kw) for kw in matched])

        # Score each pain point category
        scores = {}
        matched_keywords = {}

        for category, settings in self.pain_points.items():
            count, matched = self._count_keyword_matches(
                processed_text,
                settings.get('keywords', [])
            )

            if count > 0:
                # Apply weight
                weight = settings.get('weight', 1.0)
                scores[category] = count * weight
                matched_keywords[category] = matched

        # Sort by score
        sorted_categories = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # Determine primary category
        primary = 'unknown'
        all_categories = []

        if sorted_categories:
            primary = sorted_categories[0][0]
            # Include categories with score >= 50% of top score
            top_score = sorted_categories[0][1]
            for cat, score in sorted_categories:
                if score >= top_score * 0.5:
                    all_categories.append(cat)

        result = {
            'primary_category': primary,
            'categories': all_categories,
            'scores': {cat: round(score, 2) for cat, score in sorted_categories},
            'matched_keywords': matched_keywords,
            'is_negative': len(negative_matches) > 0,
            'negative_reasons': negative_matches
        }

        return result

    def classify_lead(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify a lead dict and add classification fields

        Args:
            lead: Lead data dict

        Returns:
            Updated lead dict with classification fields
        """
        # Combine all text fields for classification
        text_parts = []
        if lead.get('post_content'):
            text_parts.append(lead['post_content'])
        if lead.get('title'):
            text_parts.append(lead['title'])
        if lead.get('notes'):
            text_parts.append(lead['notes'])

        combined_text = ' '.join(text_parts)

        classification = self.classify(combined_text)

        # Update lead with classification
        lead['pain_point_category'] = classification['primary_category']
        lead['pain_point_categories'] = ','.join(classification['categories'])

        return lead

    def classify_leads_batch(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Classify multiple leads

        Args:
            leads: List of lead data dicts

        Returns:
            List of updated leads with classifications
        """
        classified = []
        category_counts = defaultdict(int)

        for lead in leads:
            classified_lead = self.classify_lead(lead)
            classified.append(classified_lead)
            category_counts[classified_lead['pain_point_category']] += 1

        logger.info(f"Classified {len(leads)} leads: {dict(category_counts)}")
        return classified

    def get_category_description(self, category: str) -> str:
        """Get human-readable description of a category"""
        if category in self.pain_points:
            return self.pain_points[category].get('description', category)
        return category

    def get_category_keywords(self, category: str) -> List[str]:
        """Get keywords for a category"""
        if category in self.pain_points:
            return self.pain_points[category].get('keywords', [])
        return []

    def get_all_categories(self) -> List[Dict[str, Any]]:
        """Get info about all categories"""
        return [
            {
                'name': name,
                'description': settings.get('description', name),
                'weight': settings.get('weight', 1.0),
                'keyword_count': len(settings.get('keywords', []))
            }
            for name, settings in self.pain_points.items()
        ]

    def analyze_text(self, text: str) -> str:
        """
        Analyze text and return human-readable summary

        Args:
            text: Text to analyze

        Returns:
            Formatted analysis string
        """
        result = self.classify(text, return_details=True)

        lines = []
        lines.append("Pain Point Analysis")
        lines.append("=" * 40)
        lines.append(f"Primary Category: {result['primary_category'].upper()}")

        if result['categories']:
            lines.append(f"All Categories: {', '.join(result['categories'])}")

        lines.append("")
        lines.append("Scores:")
        for cat, score in result['scores'].items():
            desc = self.get_category_description(cat)
            lines.append(f"  {cat}: {score:.1f} ({desc})")

        if result['matched_keywords']:
            lines.append("")
            lines.append("Matched Keywords:")
            for cat, keywords in result['matched_keywords'].items():
                lines.append(f"  {cat}: {', '.join(keywords[:5])}")

        if result['is_negative']:
            lines.append("")
            lines.append("WARNINGS:")
            for neg_type, keyword in result['negative_reasons']:
                lines.append(f"  - {neg_type}: '{keyword}'")

        return '\n'.join(lines)


def main():
    """Test the classifier"""
    classifier = PainPointClassifier()

    # Test texts
    test_texts = [
        "Help! My books are a complete disaster. I have years of receipts in a shoebox and tax season is coming up.",
        "Looking for QuickBooks help - AppFolio won't sync properly with my accounting software.",
        "Just acquired my 10th rental property and can't keep up with the bookkeeping anymore.",
        "My CPA retired last month and I need to find a new accountant before tax season.",
        "I got an IRS notice about unreported income. Need help ASAP!",
        "Spending every weekend doing bookkeeping. Wife is tired of it. Need to outsource.",
        "I am a bookkeeper looking for new clients in the real estate space."  # Should flag as negative
    ]

    print("Pain Point Classifier Demo")
    print("=" * 60)

    for text in test_texts:
        print(f"\nText: {text[:60]}...")
        print("-" * 40)
        result = classifier.classify(text)
        print(f"Primary: {result['primary_category']}")
        print(f"All Categories: {result['categories']}")
        if result['is_negative']:
            print(f"WARNING: Negative indicators found - {result['negative_reasons']}")

    print("\n" + "=" * 60)
    print("\nAll Categories:")
    for cat_info in classifier.get_all_categories():
        print(f"  {cat_info['name']}: {cat_info['description']} (weight: {cat_info['weight']})")


if __name__ == "__main__":
    main()
