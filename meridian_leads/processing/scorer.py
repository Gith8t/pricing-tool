"""
Lead Scoring Algorithm for Meridian Lead Finder
Scores leads 1-100 based on multiple factors
"""

import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LeadScorer:
    """Score leads based on multiple criteria"""

    # Default scoring weights
    DEFAULT_WEIGHTS = {
        'portfolio_size': {
            'max_points': 30,
            'small': 10,   # 1-4 units
            'medium': 20,  # 5-10 units
            'large': 30,   # 11+ units
        },
        'urgency': {
            'max_points': 30,
            'tax_deadline': 15,
            'asap_urgent': 10,
            'audit_irs': 15,
            'recent_post': 5,  # Posted within 7 days
        },
        'budget_signals': {
            'max_points': 20,
            'paying_for_services': 10,
            'professional_titles': 10,
            'cheap_penalty': -10,
        },
        'geography': {
            'max_points': 10,
            'minnesota': 10,
            'midwest': 5,
            'other': 0,
        },
        'engagement': {
            'max_points': 10,
            'high_upvotes_threshold': 10,
            'high_upvotes': 5,
            'multiple_posts': 5,
        }
    }

    # Keywords for different scoring factors
    URGENCY_KEYWORDS = {
        'tax_deadline': [
            'tax season', 'tax deadline', 'april 15', 'extension', 'filing deadline',
            'before taxes', 'need by', 'year-end', 'asap tax', 'urgent tax'
        ],
        'asap_urgent': [
            'asap', 'urgent', 'urgently', 'immediately', 'right away', 'as soon as',
            'emergency', 'desperate', 'need now', 'this week', 'today'
        ],
        'audit_irs': [
            'irs', 'audit', 'audited', 'irs letter', 'irs notice', 'cp2000',
            'penalty', 'penalties', 'back taxes', 'compliance', 'tax problem'
        ]
    }

    BUDGET_POSITIVE_KEYWORDS = [
        'pay', 'paying', 'budget', 'invest in', 'worth it', 'willing to spend',
        'hire', 'professional', 'quality over', 'don\'t want cheap'
    ]

    BUDGET_NEGATIVE_KEYWORDS = [
        'cheap', 'cheapest', 'free', 'diy', 'do it myself', 'can\'t afford',
        'budget constraint', 'on a budget', 'no money', 'inexpensive'
    ]

    PROFESSIONAL_KEYWORDS = [
        'llc', 'inc', 'corp', 'business owner', 'ceo', 'founder', 'owner',
        'investor', 'portfolio', 'managing partner', 'principal', 'managing member'
    ]

    PORTFOLIO_KEYWORDS = [
        'portfolio', 'doors', 'units', 'properties', 'rentals', 'sfr', 'sfh',
        'multifamily', 'duplex', 'triplex', 'quadplex', 'fourplex'
    ]

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.weights = self._init_weights()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _init_weights(self) -> Dict[str, Any]:
        """Initialize weights from config or defaults"""
        config_weights = self.config.get('scoring', {})

        # Merge with defaults
        weights = dict(self.DEFAULT_WEIGHTS)
        for category, values in config_weights.items():
            if category in weights:
                weights[category].update(values)
            else:
                weights[category] = values

        return weights

    def _has_keyword_match(self, text: str, keywords: List[str]) -> bool:
        """Check if text contains any of the keywords"""
        if not text:
            return False
        text_lower = text.lower()
        return any(kw.lower() in text_lower for kw in keywords)

    def _count_keyword_matches(self, text: str, keywords: List[str]) -> int:
        """Count how many keywords match"""
        if not text:
            return 0
        text_lower = text.lower()
        return sum(1 for kw in keywords if kw.lower() in text_lower)

    def _extract_unit_count(self, text: str) -> Tuple[int, str]:
        """
        Extract unit count from text

        Returns:
            Tuple of (unit_count, size_category)
        """
        if not text:
            return 0, None

        patterns = [
            r'(\d+)\s*(?:units?|doors?|properties|rentals?)',
            r'(?:have|own|manage|portfolio of)\s*(\d+)',
            r'(\d+)\s*(?:plex|unit building)',
            r'(\d+)\+?\s*(?:unit|door|property)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    count = int(match.group(1))
                    if count <= 4:
                        return count, 'small'
                    elif count <= 10:
                        return count, 'medium'
                    else:
                        return count, 'large'
                except ValueError:
                    pass

        # Check for size keywords
        if any(word in text.lower() for word in ['large portfolio', 'many properties', 'dozens']):
            return 12, 'large'
        elif any(word in text.lower() for word in ['few properties', 'couple', 'first property']):
            return 2, 'small'

        return 0, None

    def score_portfolio_size(self, lead: Dict[str, Any]) -> Tuple[int, str]:
        """
        Score based on portfolio size

        Returns:
            Tuple of (points, reasoning)
        """
        weights = self.weights.get('portfolio_size', {})
        max_points = weights.get('max_points', 30)

        # Check if already extracted
        size = lead.get('portfolio_size_estimate')
        units = lead.get('units_mentioned', 0)

        # Try to extract from content if not set
        if not size:
            text = lead.get('post_content', '') or ''
            units, size = self._extract_unit_count(text)

        if size == 'large':
            points = weights.get('large', 30)
            reason = f"Large portfolio ({units}+ units)" if units else "Large portfolio detected"
        elif size == 'medium':
            points = weights.get('medium', 20)
            reason = f"Medium portfolio ({units} units)" if units else "Medium portfolio (5-10 units)"
        elif size == 'small':
            points = weights.get('small', 10)
            reason = f"Small portfolio ({units} units)" if units else "Small portfolio (1-4 units)"
        else:
            points = 0
            reason = "Portfolio size unknown"

        return min(points, max_points), reason

    def score_urgency(self, lead: Dict[str, Any]) -> Tuple[int, str]:
        """
        Score based on urgency signals

        Returns:
            Tuple of (points, reasoning)
        """
        weights = self.weights.get('urgency', {})
        max_points = weights.get('max_points', 30)

        text = lead.get('post_content', '') or ''
        points = 0
        reasons = []

        # Tax deadline
        if self._has_keyword_match(text, self.URGENCY_KEYWORDS['tax_deadline']):
            tax_points = weights.get('tax_deadline', 15)
            points += tax_points
            reasons.append(f"Tax deadline mention (+{tax_points})")

        # ASAP/Urgent
        if self._has_keyword_match(text, self.URGENCY_KEYWORDS['asap_urgent']):
            asap_points = weights.get('asap_urgent', 10)
            points += asap_points
            reasons.append(f"Urgent need (+{asap_points})")

        # IRS/Audit
        if self._has_keyword_match(text, self.URGENCY_KEYWORDS['audit_irs']):
            audit_points = weights.get('audit_irs', 15)
            points += audit_points
            reasons.append(f"IRS/audit mention (+{audit_points})")

        # Recent post
        post_date = lead.get('post_date')
        if post_date:
            if isinstance(post_date, str):
                try:
                    post_date = datetime.fromisoformat(post_date)
                except:
                    post_date = None

            if post_date and (datetime.utcnow() - post_date) <= timedelta(days=7):
                recent_points = weights.get('recent_post', 5)
                points += recent_points
                reasons.append(f"Posted within 7 days (+{recent_points})")

        # Cap at max
        points = min(points, max_points)
        reason = "; ".join(reasons) if reasons else "No urgency signals"

        return points, reason

    def score_budget_signals(self, lead: Dict[str, Any]) -> Tuple[int, str]:
        """
        Score based on budget/paying signals

        Returns:
            Tuple of (points, reasoning)
        """
        weights = self.weights.get('budget_signals', {})
        max_points = weights.get('max_points', 20)

        text = (lead.get('post_content', '') or '') + ' ' + (lead.get('title', '') or '')
        points = 0
        reasons = []

        # Positive: Paying for services
        if self._has_keyword_match(text, self.BUDGET_POSITIVE_KEYWORDS):
            pay_points = weights.get('paying_for_services', 10)
            points += pay_points
            reasons.append(f"Willing to pay (+{pay_points})")

        # Positive: Professional titles
        if self._has_keyword_match(text, self.PROFESSIONAL_KEYWORDS):
            pro_points = weights.get('professional_titles', 10)
            points += pro_points
            reasons.append(f"Professional/business owner (+{pro_points})")

        # Negative: Cheap/Free/DIY
        if self._has_keyword_match(text, self.BUDGET_NEGATIVE_KEYWORDS):
            penalty = weights.get('cheap_penalty', -10)
            points += penalty
            reasons.append(f"Looking for cheap/free ({penalty})")

        # Cap at range [0, max]
        points = max(0, min(points, max_points))
        reason = "; ".join(reasons) if reasons else "No budget signals"

        return points, reason

    def score_geography(self, lead: Dict[str, Any]) -> Tuple[int, str]:
        """
        Score based on geographic location

        Returns:
            Tuple of (points, reasoning)
        """
        weights = self.weights.get('geography', {})
        max_points = weights.get('max_points', 10)

        # Check flags if already set
        if lead.get('is_minnesota'):
            mn_points = weights.get('minnesota', 10)
            return min(mn_points, max_points), f"Minnesota location (+{mn_points})"

        if lead.get('is_midwest'):
            mw_points = weights.get('midwest', 5)
            return min(mw_points, max_points), f"Midwest location (+{mw_points})"

        # Try to detect from text
        text = lead.get('post_content', '') or ''
        location = lead.get('location', '') or ''
        combined = f"{text} {location}".lower()

        mn_keywords = ['minnesota', 'minneapolis', 'st. paul', 'twin cities', 'brooklyn park']
        if any(kw in combined for kw in mn_keywords):
            mn_points = weights.get('minnesota', 10)
            return min(mn_points, max_points), f"Minnesota detected (+{mn_points})"

        midwest = ['wisconsin', 'iowa', 'illinois', 'michigan', 'ohio', 'indiana',
                   'north dakota', 'south dakota']
        if any(state in combined for state in midwest):
            mw_points = weights.get('midwest', 5)
            return min(mw_points, max_points), f"Midwest detected (+{mw_points})"

        return 0, "No location or outside Midwest"

    def score_engagement(self, lead: Dict[str, Any]) -> Tuple[int, str]:
        """
        Score based on engagement metrics

        Returns:
            Tuple of (points, reasoning)
        """
        weights = self.weights.get('engagement', {})
        max_points = weights.get('max_points', 10)

        points = 0
        reasons = []

        # High upvotes (for Reddit)
        upvotes = lead.get('upvotes', 0) or 0
        threshold = weights.get('high_upvotes_threshold', 10)
        if upvotes >= threshold:
            upvote_points = weights.get('high_upvotes', 5)
            points += upvote_points
            reasons.append(f"High engagement ({upvotes} upvotes, +{upvote_points})")

        # High replies
        replies = lead.get('replies', 0) or 0
        if replies >= 5:
            reply_points = weights.get('multiple_posts', 5)
            points += reply_points
            reasons.append(f"Active discussion ({replies} replies, +{reply_points})")

        points = min(points, max_points)
        reason = "; ".join(reasons) if reasons else "Low/normal engagement"

        return points, reason

    def score_lead(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate total score for a lead

        Args:
            lead: Lead data dict

        Returns:
            Updated lead with score and reasoning
        """
        scores = {}
        reasons = []

        # Portfolio Size (0-30)
        score, reason = self.score_portfolio_size(lead)
        scores['portfolio_size'] = score
        reasons.append(f"Portfolio: {reason}")

        # Urgency (0-30)
        score, reason = self.score_urgency(lead)
        scores['urgency'] = score
        reasons.append(f"Urgency: {reason}")

        # Budget Signals (0-20)
        score, reason = self.score_budget_signals(lead)
        scores['budget_signals'] = score
        reasons.append(f"Budget: {reason}")

        # Geography (0-10)
        score, reason = self.score_geography(lead)
        scores['geography'] = score
        reasons.append(f"Geography: {reason}")

        # Engagement (0-10)
        score, reason = self.score_engagement(lead)
        scores['engagement'] = score
        reasons.append(f"Engagement: {reason}")

        # Calculate total (max 100)
        total_score = sum(scores.values())
        total_score = max(1, min(100, total_score))  # Clamp to 1-100

        # Update lead
        lead['lead_score'] = total_score
        lead['score_reasoning'] = '\n'.join(reasons)
        lead['score_breakdown'] = scores

        return lead

    def score_leads_batch(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Score multiple leads

        Args:
            leads: List of lead data dicts

        Returns:
            List of scored leads
        """
        scored = []
        for lead in leads:
            scored_lead = self.score_lead(lead)
            scored.append(scored_lead)

        # Sort by score descending
        scored.sort(key=lambda x: x.get('lead_score', 0), reverse=True)

        # Log summary
        high_priority = sum(1 for l in scored if l.get('lead_score', 0) >= 70)
        avg_score = sum(l.get('lead_score', 0) for l in scored) / len(scored) if scored else 0
        logger.info(f"Scored {len(scored)} leads. High priority: {high_priority}, Avg score: {avg_score:.1f}")

        return scored

    def get_score_explanation(self, lead: Dict[str, Any]) -> str:
        """
        Get detailed explanation of a lead's score

        Args:
            lead: Scored lead dict

        Returns:
            Formatted explanation string
        """
        lines = []
        lines.append(f"Lead Score: {lead.get('lead_score', 0)}/100")
        lines.append("=" * 40)

        breakdown = lead.get('score_breakdown', {})
        for category, score in breakdown.items():
            max_points = self.weights.get(category, {}).get('max_points', 0)
            lines.append(f"{category.replace('_', ' ').title()}: {score}/{max_points}")

        lines.append("")
        lines.append("Details:")
        reasoning = lead.get('score_reasoning', '')
        for line in reasoning.split('\n'):
            lines.append(f"  {line}")

        return '\n'.join(lines)

    def get_priority_tier(self, score: int) -> str:
        """Get priority tier based on score"""
        if score >= 70:
            return "HIGH"
        elif score >= 50:
            return "MEDIUM"
        elif score >= 30:
            return "LOW"
        else:
            return "VERY LOW"


def main():
    """Test the scorer"""
    scorer = LeadScorer()

    # Test leads
    test_leads = [
        {
            'post_content': "Help! I own 12 rental properties in Minnesota and my books are a disaster. Tax deadline is coming up ASAP and I'm willing to pay for professional help.",
            'post_date': datetime.utcnow(),
            'upvotes': 25,
            'replies': 10,
            'is_minnesota': True
        },
        {
            'post_content': "Looking for cheap bookkeeping solution for my 2 rental properties. Want to DIY but need some guidance.",
            'post_date': datetime.utcnow() - timedelta(days=14),
            'upvotes': 3,
            'replies': 2
        },
        {
            'post_content': "My CPA retired and I need a new accountant for my 8-unit portfolio in Wisconsin. IRS sent me a notice.",
            'post_date': datetime.utcnow() - timedelta(days=3),
            'upvotes': 8,
            'replies': 5,
            'is_midwest': True
        }
    ]

    print("Lead Scoring Demo")
    print("=" * 60)

    for i, lead in enumerate(test_leads, 1):
        scored_lead = scorer.score_lead(lead)

        print(f"\nLead {i}:")
        print(f"Content: {lead['post_content'][:60]}...")
        print(f"Total Score: {scored_lead['lead_score']}/100")
        print(f"Priority: {scorer.get_priority_tier(scored_lead['lead_score'])}")
        print("\nBreakdown:")
        for cat, score in scored_lead['score_breakdown'].items():
            print(f"  {cat}: {score}")


if __name__ == "__main__":
    main()
