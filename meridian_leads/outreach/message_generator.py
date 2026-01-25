"""
Outreach Message Generator for Meridian Lead Finder
Generates personalized outreach messages based on platform and pain point
"""

import random
from typing import Dict, Any, List, Optional
import yaml
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MessageGenerator:
    """Generate personalized outreach messages"""

    # Platform-specific templates
    TEMPLATES = {
        'biggerpockets': {
            'max_words': 150,
            'tone': 'professional but community-friendly',
            'template': """Hey {name}, saw your post about {pain_point_reference} - that's a super common issue with rental portfolios.

I run a bookkeeping practice specializing in real estate investors and we've solved this exact problem for several clients. {value_tip}

If you want, I can share more details - or happy to jump on a 15-min call if you're still stuck. No pressure either way!"""
        },
        'reddit': {
            'max_words': 120,
            'tone': 'casual, helpful, not salesy',
            'template': """Hey! Your post in r/{subreddit} about {pain_point_reference} resonated - I work with RE investors on exactly this.

Quick tip: {value_tip}

Happy to share more if helpful, just DM me."""
        },
        'linkedin': {
            'max_words': 100,
            'tone': 'professional',
            'template': """Hi {name}, noticed you manage {portfolio_reference} - I specialize in bookkeeping for real estate investors and often help portfolios your size streamline their financials.

Would you be open to a quick chat about how others in your position handle {pain_point_reference}?"""
        },
        'email': {
            'max_words': 200,
            'tone': 'professional but warm',
            'template': """Hi {name},

I came across your post about {pain_point_reference} and it caught my attention because this is exactly what we help real estate investors solve every day.

{value_tip}

I'm the founder of Meridian Accounting - we specialize in bookkeeping for investors with rental portfolios. Our clients typically have 5-20+ units and need someone who actually understands real estate accounting.

Would you be open to a quick 15-minute call to see if we might be a fit? Here's my calendar: {calendly_link}

{email_signature}"""
        }
    }

    # Pain point references (how to mention their problem)
    PAIN_POINT_REFERENCES = {
        'mess': [
            'the bookkeeping backlog',
            'catching up on the books',
            'the bookkeeping chaos',
            'getting your finances organized',
            'the receipt pile-up'
        ],
        'scaling': [
            'scaling your bookkeeping',
            'keeping up with portfolio growth',
            'bookkeeping for your growing portfolio',
            'managing books across multiple properties',
            'the bookkeeping growing pains'
        ],
        'software': [
            'the software integration issues',
            'getting QuickBooks synced properly',
            'the AppFolio/QuickBooks headache',
            'property management software sync',
            'the tech integration challenges'
        ],
        'tax_panic': [
            'getting ready for tax season',
            'the year-end crunch',
            'tax prep for rental properties',
            'getting books to your CPA',
            'the tax deadline pressure'
        ],
        'firing': [
            'finding a new accountant',
            'the transition to a new bookkeeper',
            'your accountant situation',
            'finding the right fit for your books',
            'replacing your previous accountant'
        ],
        'diy_tired': [
            'the DIY bookkeeping burnout',
            'freeing up your weekends',
            'getting off the bookkeeping treadmill',
            'outsourcing the number crunching',
            'reclaiming your time from the books'
        ],
        'compliance': [
            'the IRS situation',
            'getting back in compliance',
            'resolving the tax notice',
            'the audit preparation',
            'fixing the compliance issues'
        ],
        'unknown': [
            'your bookkeeping needs',
            'real estate bookkeeping',
            'managing rental property finances',
            'your accounting situation',
            'rental bookkeeping'
        ]
    }

    # Value tips by pain point
    VALUE_TIPS = {
        'mess': [
            "One thing that helps is starting with bank reconciliation for just the last 3 months - it's less overwhelming and catches most of what you need.",
            "I'd suggest setting up a separate business checking account if you haven't already - makes cleanup 10x easier going forward.",
            "Try categorizing transactions in batches of 50 - it's less overwhelming than trying to do everything at once.",
            "The key is to start with your largest transactions first - they often account for 80% of the impact with 20% of the work."
        ],
        'scaling': [
            "When you hit 5+ properties, the game changer is having a standardized chart of accounts that maps directly to Schedule E lines.",
            "Most investors I work with benefit from property-level P&L tracking once they hit double-digit units.",
            "Consider using class tracking in QuickBooks to separate each property - makes analysis and tax prep much easier.",
            "A monthly close process becomes essential at scale - even just 30 minutes to verify everything balances."
        ],
        'software': [
            "The sync issues usually come from mismatched account mapping - try re-linking just your operating account first.",
            "AppFolio's QuickBooks integration works best when you do a weekly sync rather than daily - fewer duplicate issues.",
            "I've found that exporting as IIF files from AppFolio gives cleaner results than the direct sync feature.",
            "Check that your bank feeds aren't pulling in the same transactions as your property management export - that's the #1 cause of duplicates."
        ],
        'tax_panic': [
            "Focus on getting your rental income and mortgage interest right first - those are the biggest Schedule E line items.",
            "If you're behind, request an extension now and tackle the cleanup in order of tax impact.",
            "Most CPAs just need a clean P&L by property and your depreciation schedules - start there.",
            "Make sure you have your 1099s from property managers and mortgage statements - those are the critical docs."
        ],
        'firing': [
            "When transitioning accountants, get a copy of your prior year tax returns and depreciation schedules ASAP.",
            "Ask your outgoing CPA for a trial balance - it makes the handoff to a new accountant much smoother.",
            "Make sure to get your QuickBooks file backup before the transition - some CPAs restrict access after you leave.",
            "Document any special situations or recurring entries your previous accountant handled - new ones need this context."
        ],
        'diy_tired': [
            "The weekends are never coming back once you have enough properties - outsourcing the books usually pays for itself in time saved.",
            "Most DIY landlords I work with save 10-15 hours/month once they hand off bookkeeping.",
            "Start by outsourcing just the bank reconciliation - it's the most time-consuming part and easiest to delegate.",
            "The math usually works out: if your time is worth $50/hour and you're spending 15 hours/month, that's $750 of your time."
        ],
        'compliance': [
            "IRS notices are usually fixable - respond within 30 days with documentation and most issues get resolved.",
            "CP2000 notices often come from unreported 1099s - pull your wage and income transcript from IRS.gov to see what they have on file.",
            "Audit-proofing starts with good records - make sure you have receipts backed up digitally for all expenses.",
            "Most compliance issues stem from simple mismatches - your numbers vs what was reported to the IRS by third parties."
        ],
        'unknown': [
            "The biggest mistake I see is mixing personal and rental expenses in one account - a separate account solves 80% of bookkeeping headaches.",
            "Consistency matters more than perfection - pick a system and stick with it.",
            "Most real estate investors underestimate how complex Schedule E gets once you have multiple properties.",
            "Having clean monthly books makes everything easier - tax prep, refinancing, selling properties."
        ]
    }

    # Email subject line templates
    EMAIL_SUBJECTS = {
        'mess': [
            "Quick question about your rental bookkeeping",
            "Saw your post about catching up on books",
            "Fellow real estate bookkeeping nerd here"
        ],
        'scaling': [
            "Bookkeeping for growing portfolios",
            "Saw you're expanding - bookkeeping question",
            "Scaling your rental bookkeeping"
        ],
        'software': [
            "Re: QuickBooks/property management sync",
            "Saw your software integration question",
            "Quick fix for that sync issue"
        ],
        'tax_panic': [
            "Tax season bookkeeping help",
            "Getting your books CPA-ready",
            "RE investor tax prep question"
        ],
        'firing': [
            "Transitioning to a new bookkeeper",
            "Re: looking for new accountant",
            "Rental bookkeeping services"
        ],
        'diy_tired': [
            "Outsourcing your rental bookkeeping",
            "Getting your weekends back",
            "Professional bookkeeping for RE investors"
        ],
        'compliance': [
            "IRS notice response help",
            "Getting back in compliance",
            "Rental bookkeeping compliance"
        ],
        'unknown': [
            "Real estate bookkeeping question",
            "Bookkeeping for rental investors",
            "Quick question about your properties"
        ]
    }

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self._init_company_info()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _init_company_info(self):
        """Initialize company info from config"""
        company = self.config.get('company', {})
        self.company_name = company.get('name', 'Meridian Accounting and Advisory Services, LLC')
        self.calendly_link = company.get('calendly_link', 'https://calendly.com/meridian-accounting')
        self.email_signature = company.get('email_signature', '''Best regards,

Meridian Accounting and Advisory Services
Specialized Bookkeeping for Real Estate Investors
Brooklyn Park, Minnesota | Serving Clients Nationwide''')

    def _get_pain_point_reference(self, pain_point: str) -> str:
        """Get a natural reference to the pain point"""
        references = self.PAIN_POINT_REFERENCES.get(pain_point, self.PAIN_POINT_REFERENCES['unknown'])
        return random.choice(references)

    def _get_value_tip(self, pain_point: str) -> str:
        """Get a relevant value tip"""
        tips = self.VALUE_TIPS.get(pain_point, self.VALUE_TIPS['unknown'])
        return random.choice(tips)

    def _get_name(self, lead: Dict[str, Any]) -> str:
        """Get a name to use in the message"""
        if lead.get('name'):
            # Use first name only
            return lead['name'].split()[0]
        if lead.get('platform_username'):
            username = lead['platform_username']
            # Clean up Reddit-style usernames
            if not username.startswith('u/') and not username.startswith('/u/'):
                return username
            return username.replace('u/', '').replace('/u/', '')
        return 'there'

    def _get_portfolio_reference(self, lead: Dict[str, Any]) -> str:
        """Get a reference to their portfolio size"""
        units = lead.get('units_mentioned')
        size = lead.get('portfolio_size_estimate')

        if units:
            return f"{units} rental properties"
        elif size == 'large':
            return "a sizable portfolio"
        elif size == 'medium':
            return "several properties"
        elif size == 'small':
            return "rental properties"
        else:
            return "real estate investments"

    def generate_message(self, lead: Dict[str, Any], platform: str = None) -> Dict[str, Any]:
        """
        Generate a personalized outreach message

        Args:
            lead: Lead data dict
            platform: Override platform (uses lead's platform if not specified)

        Returns:
            Dict with message content and metadata
        """
        platform = platform or lead.get('platform', 'email')
        pain_point = lead.get('pain_point_category', 'unknown')

        # Get template
        template_config = self.TEMPLATES.get(platform, self.TEMPLATES['email'])
        template = template_config['template']

        # Generate components
        name = self._get_name(lead)
        pain_point_reference = self._get_pain_point_reference(pain_point)
        value_tip = self._get_value_tip(pain_point)
        portfolio_reference = self._get_portfolio_reference(lead)
        subreddit = lead.get('subreddit', 'realestateinvesting')

        # Fill template
        message = template.format(
            name=name,
            pain_point_reference=pain_point_reference,
            value_tip=value_tip,
            portfolio_reference=portfolio_reference,
            subreddit=subreddit,
            calendly_link=self.calendly_link,
            email_signature=self.email_signature
        )

        # Generate subject lines for email
        subject_lines = []
        if platform == 'email':
            subjects = self.EMAIL_SUBJECTS.get(pain_point, self.EMAIL_SUBJECTS['unknown'])
            subject_lines = subjects[:3]

        return {
            'platform': platform,
            'message_type': 'initial',
            'message_content': message.strip(),
            'subject_lines': subject_lines,
            'lead_id': lead.get('id'),
            'pain_point': pain_point,
            'generated_at': datetime.utcnow().isoformat(),
            'word_count': len(message.split()),
            'max_words': template_config['max_words'],
            'tone': template_config['tone']
        }

    def generate_for_all_platforms(self, lead: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Generate messages for all platforms

        Args:
            lead: Lead data dict

        Returns:
            Dict of platform -> message data
        """
        messages = {}
        for platform in self.TEMPLATES.keys():
            messages[platform] = self.generate_message(lead, platform)
        return messages

    def preview_message(self, lead: Dict[str, Any], platform: str = None) -> str:
        """
        Generate a formatted preview of the message

        Args:
            lead: Lead data dict
            platform: Target platform

        Returns:
            Formatted string for display
        """
        result = self.generate_message(lead, platform)

        lines = []
        lines.append(f"Platform: {result['platform'].upper()}")
        lines.append(f"Pain Point: {result['pain_point']}")
        lines.append(f"Word Count: {result['word_count']}/{result['max_words']}")
        lines.append(f"Tone: {result['tone']}")
        lines.append("")

        if result['subject_lines']:
            lines.append("Subject Line Options:")
            for i, subject in enumerate(result['subject_lines'], 1):
                lines.append(f"  {i}. {subject}")
            lines.append("")

        lines.append("Message:")
        lines.append("-" * 40)
        lines.append(result['message_content'])
        lines.append("-" * 40)

        return '\n'.join(lines)

    def generate_batch(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate messages for multiple leads

        Args:
            leads: List of lead data dicts

        Returns:
            List of message data dicts
        """
        messages = []
        for lead in leads:
            message = self.generate_message(lead)
            messages.append(message)
        return messages


def main():
    """Test the message generator"""
    generator = MessageGenerator()

    # Test lead
    test_lead = {
        'name': 'Mike Johnson',
        'platform': 'reddit',
        'platform_username': 'landlord_mike',
        'pain_point_category': 'mess',
        'portfolio_size_estimate': 'medium',
        'units_mentioned': 8,
        'subreddit': 'landlords',
        'post_content': "My books are a disaster. Have 8 rental properties and haven't touched QuickBooks in months."
    }

    print("Message Generator Demo")
    print("=" * 60)

    # Generate for each platform
    for platform in ['reddit', 'biggerpockets', 'linkedin', 'email']:
        print(f"\n{platform.upper()} MESSAGE:")
        print("-" * 40)
        result = generator.generate_message(test_lead, platform)
        print(result['message_content'])

        if result['subject_lines']:
            print(f"\nSubject lines: {result['subject_lines']}")

        print()


if __name__ == "__main__":
    main()
