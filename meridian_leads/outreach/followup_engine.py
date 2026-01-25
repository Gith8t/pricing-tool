"""
Follow-up Sequence Engine for Meridian Lead Finder
Manages automated follow-up sequences for leads
"""

import random
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FollowupEngine:
    """Manage follow-up sequences for leads"""

    # Follow-up sequence configuration
    SEQUENCE = {
        'day_0': {
            'type': 'initial',
            'days_after_previous': 0,
            'description': 'Initial personalized outreach'
        },
        'day_3': {
            'type': 'followup_1',
            'days_after_previous': 3,
            'description': 'First follow-up with additional value'
        },
        'day_7': {
            'type': 'followup_2',
            'days_after_previous': 4,  # 4 days after followup_1 = day 7
            'description': 'Share relevant content piece'
        },
        'day_14': {
            'type': 'followup_3',
            'days_after_previous': 7,  # 7 days after followup_2 = day 14
            'description': 'Direct question approach'
        },
        'day_30': {
            'type': 'newsletter',
            'days_after_previous': 16,  # 16 days after followup_3 = day 30
            'description': 'Add to newsletter, stop direct outreach'
        }
    }

    # Follow-up message templates
    FOLLOWUP_TEMPLATES = {
        'followup_1': {
            'reddit': """Just bumping this - also wanted to mention {secondary_tip}

Let me know if you'd like to chat!""",

            'biggerpockets': """Hey {name}, just following up on my earlier message. Also wanted to mention:

{secondary_tip}

Happy to help if you're still working through this!""",

            'linkedin': """Hi {name}, following up on my previous message. One more thought:

{secondary_tip}

Let me know if you'd like to connect.""",

            'email': """Hi {name},

Just following up on my previous email. I also wanted to mention:

{secondary_tip}

Would you be open to a quick 15-minute call this week?

{email_signature}"""
        },
        'followup_2': {
            'reddit': """Thought you might find this useful: {content_link}

No pressure - just sharing in case it helps with what you were dealing with!""",

            'biggerpockets': """Hey {name}, came across this resource that might help with what you mentioned:

{content_link}

Hope it's useful!""",

            'linkedin': """Hi {name}, thought this might be relevant to your situation:

{content_link}

Let me know if you'd like to discuss.""",

            'email': """Hi {name},

I came across this resource that might help with what you mentioned in your post:

{content_link}

Many of the investors I work with have found it helpful.

Would you be open to a brief call to discuss your specific situation?

{email_signature}"""
        },
        'followup_3': {
            'reddit': """Hey {name}, still dealing with {pain_point}? Happy to help if timing's better now.

Feel free to reach out whenever makes sense!""",

            'biggerpockets': """Hey {name}, just checking in - still working on {pain_point}?

If the timing is better now, I'm happy to chat. No pressure either way!""",

            'linkedin': """Hi {name}, wanted to check in - are you still working through {pain_point}?

Happy to connect if it would be helpful.""",

            'email': """Hi {name},

I wanted to check in one more time - are you still dealing with {pain_point}?

If the timing is better now, I'd be happy to schedule a quick call to see if I can help.

If you're all set or this isn't a priority right now, no worries at all - feel free to reach out anytime in the future.

{email_signature}"""
        }
    }

    # Secondary tips (different from initial tips)
    SECONDARY_TIPS = {
        'mess': [
            "Something else that helps: taking photos of receipts with your phone and using an app like Dext or HubDoc to auto-categorize them.",
            "Another quick win is to set up automatic bank feed imports in QuickBooks - it saves hours of manual data entry.",
            "Pro tip: create a 'suspense' category for transactions you're not sure about, then clean those up monthly rather than getting stuck."
        ],
        'scaling': [
            "Also worth considering: setting up a property-level chart of accounts now saves a ton of headache when tax time comes.",
            "Many investors find that a monthly 30-minute review call with their bookkeeper catches issues before they snowball.",
            "Consider setting up each property as a separate class or location in your accounting software - makes reporting much cleaner."
        ],
        'software': [
            "Also, make sure your bank isn't auto-categorizing transactions differently than your property management software - that causes a lot of sync issues.",
            "Try clearing your bank feeds and re-importing just the last 30 days - sometimes that fixes persistent sync problems.",
            "Check if there's a newer integration available - software companies update these connectors regularly."
        ],
        'tax_panic': [
            "Also, if you haven't already, pull your IRS transcript online - it shows what income they have on file for you.",
            "Quick tip: organize your documents by property first, then by type - makes CPA handoff much smoother.",
            "Don't forget to gather your property insurance statements and property tax bills - those are easy deductions to miss."
        ],
        'firing': [
            "Also important: get copies of your depreciation schedules from your previous accountant - those are critical for future tax returns.",
            "Make sure to request your QuickBooks backup file if they were hosting it - you'll need that for continuity.",
            "Ask for a summary of any unusual transactions or adjustments they made - context helps the new person."
        ],
        'diy_tired': [
            "Another thought: most bookkeepers can work off photos of receipts and bank feeds - you don't need to organize everything first.",
            "Even just outsourcing bank reconciliation (the most tedious part) frees up 5+ hours/month for most investors.",
            "Consider that a good bookkeeper often finds missed deductions that pay for themselves."
        ],
        'compliance': [
            "Also, make sure to keep copies of everything you send to the IRS - document your responses thoroughly.",
            "Consider pulling your IRS account transcript to see the full picture of what they have on file.",
            "Don't panic - most IRS notices are resolved with simple documentation and explanation."
        ],
        'unknown': [
            "By the way, having clean books also makes refinancing and selling properties much easier when the time comes.",
            "Something to consider: good bookkeeping often uncovers tax deductions that more than offset the cost.",
            "Most successful investors I work with spend less than an hour per month on their books once they have a good system."
        ]
    }

    # Content resources for day 7 follow-up
    CONTENT_RESOURCES = {
        'mess': {
            'title': "Real Estate Investor's Guide to Catching Up on Bookkeeping",
            'url': "[Your blog/resource link here]"
        },
        'scaling': {
            'title': "Scaling Your Bookkeeping: A Guide for Growing Portfolios",
            'url': "[Your blog/resource link here]"
        },
        'software': {
            'title': "Property Management Software + QuickBooks Integration Guide",
            'url': "[Your blog/resource link here]"
        },
        'tax_panic': {
            'title': "Last-Minute Tax Prep Checklist for Rental Property Owners",
            'url': "[Your blog/resource link here]"
        },
        'firing': {
            'title': "How to Transition to a New Bookkeeper/Accountant",
            'url': "[Your blog/resource link here]"
        },
        'diy_tired': {
            'title': "When to Hire a Bookkeeper: The Real ROI for Real Estate Investors",
            'url': "[Your blog/resource link here]"
        },
        'compliance': {
            'title': "Responding to IRS Notices: A Guide for Landlords",
            'url': "[Your blog/resource link here]"
        },
        'unknown': {
            'title': "Bookkeeping Basics for Real Estate Investors",
            'url': "[Your blog/resource link here]"
        }
    }

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self._init_company_info()
        self._load_content_resources()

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
        self.email_signature = company.get('email_signature', '''Best regards,

Meridian Accounting and Advisory Services
Specialized Bookkeeping for Real Estate Investors''')

    def _load_content_resources(self):
        """Load content resources from config if available"""
        config_resources = self.config.get('content_resources', [])
        if config_resources:
            for resource in config_resources:
                pain_points = resource.get('pain_points', [])
                for pp in pain_points:
                    if pp in self.CONTENT_RESOURCES:
                        self.CONTENT_RESOURCES[pp] = {
                            'title': resource.get('title', ''),
                            'url': resource.get('url', '')
                        }

    def get_next_followup_type(self, current_stage: int) -> Optional[str]:
        """
        Get the next follow-up type based on current sequence stage

        Args:
            current_stage: Current sequence stage (0=new, 1=initial sent, etc.)

        Returns:
            Next message type or None if sequence complete
        """
        stage_mapping = {
            0: 'initial',
            1: 'followup_1',
            2: 'followup_2',
            3: 'followup_3',
            4: 'newsletter'
        }
        return stage_mapping.get(current_stage)

    def get_days_until_next_followup(self, current_stage: int, last_contact: datetime) -> int:
        """
        Calculate days until next follow-up is due

        Args:
            current_stage: Current sequence stage
            last_contact: Date of last contact

        Returns:
            Days until next follow-up (negative if overdue)
        """
        if current_stage >= 4:
            return 999  # No more follow-ups

        days_mapping = {
            0: 0,   # Immediate initial outreach
            1: 3,   # 3 days after initial
            2: 7,   # 7 days total
            3: 14,  # 14 days total
            4: 30   # 30 days total
        }

        target_days = days_mapping.get(current_stage, 999)

        if last_contact:
            days_elapsed = (datetime.utcnow() - last_contact).days
            return target_days - days_elapsed
        else:
            return 0  # Ready for initial outreach

    def is_followup_due(self, lead: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Check if a follow-up is due for a lead

        Args:
            lead: Lead data dict

        Returns:
            Tuple of (is_due, followup_type)
        """
        # Don't follow up if they responded
        if lead.get('response_received'):
            return False, None

        # Don't follow up on certain statuses
        skip_statuses = ['replied', 'call_scheduled', 'proposal', 'won', 'lost']
        if lead.get('status') in skip_statuses:
            return False, None

        current_stage = lead.get('sequence_stage', 0)
        last_contact = lead.get('last_contact_date')

        # Convert string to datetime if needed
        if isinstance(last_contact, str):
            try:
                last_contact = datetime.fromisoformat(last_contact)
            except:
                last_contact = None

        days_until = self.get_days_until_next_followup(current_stage, last_contact)
        next_type = self.get_next_followup_type(current_stage)

        return days_until <= 0 and next_type is not None, next_type

    def generate_followup_message(self, lead: Dict[str, Any],
                                   followup_type: str = None) -> Optional[Dict[str, Any]]:
        """
        Generate a follow-up message for a lead

        Args:
            lead: Lead data dict
            followup_type: Type of follow-up (followup_1, followup_2, followup_3)

        Returns:
            Dict with message content and metadata, or None if not applicable
        """
        if not followup_type:
            is_due, followup_type = self.is_followup_due(lead)
            if not is_due:
                return None

        if followup_type == 'initial':
            # Initial messages should use MessageGenerator
            return None

        if followup_type == 'newsletter':
            return {
                'platform': lead.get('platform', 'email'),
                'message_type': 'newsletter',
                'message_content': None,
                'action': 'add_to_newsletter',
                'lead_id': lead.get('id'),
                'note': 'Add to monthly newsletter list, stop direct outreach'
            }

        # Get platform and pain point
        platform = lead.get('platform', 'email')
        if platform not in ['reddit', 'biggerpockets', 'linkedin', 'email']:
            platform = 'email'

        pain_point = lead.get('pain_point_category', 'unknown')

        # Get template
        templates = self.FOLLOWUP_TEMPLATES.get(followup_type, {})
        template = templates.get(platform, templates.get('email', ''))

        # Get name
        name = 'there'
        if lead.get('name'):
            name = lead['name'].split()[0]
        elif lead.get('platform_username'):
            name = lead['platform_username']

        # Generate message content
        if followup_type == 'followup_1':
            secondary_tip = random.choice(self.SECONDARY_TIPS.get(pain_point, self.SECONDARY_TIPS['unknown']))
            message = template.format(
                name=name,
                secondary_tip=secondary_tip,
                email_signature=self.email_signature
            )

        elif followup_type == 'followup_2':
            content = self.CONTENT_RESOURCES.get(pain_point, self.CONTENT_RESOURCES['unknown'])
            content_link = f"{content['title']}\n{content['url']}"
            message = template.format(
                name=name,
                content_link=content_link,
                email_signature=self.email_signature
            )

        elif followup_type == 'followup_3':
            pain_point_text = self._get_pain_point_text(pain_point)
            message = template.format(
                name=name,
                pain_point=pain_point_text,
                email_signature=self.email_signature
            )

        else:
            return None

        return {
            'platform': platform,
            'message_type': followup_type,
            'message_content': message.strip(),
            'lead_id': lead.get('id'),
            'pain_point': pain_point,
            'generated_at': datetime.utcnow().isoformat()
        }

    def _get_pain_point_text(self, pain_point: str) -> str:
        """Get text description of pain point for follow-up messages"""
        texts = {
            'mess': 'the bookkeeping backlog',
            'scaling': 'scaling your bookkeeping',
            'software': 'the software sync issues',
            'tax_panic': 'tax prep',
            'firing': 'finding a new accountant',
            'diy_tired': 'the DIY bookkeeping',
            'compliance': 'the IRS situation',
            'unknown': 'the bookkeeping'
        }
        return texts.get(pain_point, 'the bookkeeping')

    def get_followups_due(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Get all leads that need follow-up

        Args:
            leads: List of lead data dicts

        Returns:
            List of dicts with lead and followup info
        """
        due = []
        for lead in leads:
            is_due, followup_type = self.is_followup_due(lead)
            if is_due:
                message = self.generate_followup_message(lead, followup_type)
                due.append({
                    'lead': lead,
                    'followup_type': followup_type,
                    'message': message,
                    'days_overdue': -self.get_days_until_next_followup(
                        lead.get('sequence_stage', 0),
                        lead.get('last_contact_date')
                    )
                })

        # Sort by days overdue (most overdue first)
        due.sort(key=lambda x: x['days_overdue'], reverse=True)

        return due

    def get_sequence_summary(self, lead: Dict[str, Any]) -> str:
        """
        Get a summary of the lead's position in the sequence

        Args:
            lead: Lead data dict

        Returns:
            Formatted summary string
        """
        current_stage = lead.get('sequence_stage', 0)
        last_contact = lead.get('last_contact_date')
        response = lead.get('response_received', False)

        lines = []
        lines.append(f"Sequence Stage: {current_stage}/4")

        stage_names = ['Not contacted', 'Initial sent', 'Follow-up 1 sent',
                       'Follow-up 2 sent', 'Follow-up 3 sent', 'Newsletter']
        lines.append(f"Status: {stage_names[min(current_stage, 5)]}")

        if last_contact:
            if isinstance(last_contact, str):
                last_contact = datetime.fromisoformat(last_contact)
            days_ago = (datetime.utcnow() - last_contact).days
            lines.append(f"Last Contact: {days_ago} days ago")

        if response:
            lines.append("Response: YES - Awaiting action")
        else:
            is_due, next_type = self.is_followup_due(lead)
            if is_due:
                lines.append(f"Next Action: {next_type} - DUE NOW")
            elif current_stage < 4:
                days_until = self.get_days_until_next_followup(current_stage, last_contact)
                lines.append(f"Next Action: {self.get_next_followup_type(current_stage)} in {days_until} days")
            else:
                lines.append("Next Action: Added to newsletter")

        return '\n'.join(lines)


def main():
    """Test the follow-up engine"""
    engine = FollowupEngine()

    # Test leads at different stages
    test_leads = [
        {
            'id': 1,
            'name': 'John Smith',
            'platform': 'reddit',
            'pain_point_category': 'mess',
            'sequence_stage': 1,
            'last_contact_date': datetime.utcnow() - timedelta(days=4),
            'response_received': False
        },
        {
            'id': 2,
            'name': 'Jane Doe',
            'platform': 'biggerpockets',
            'pain_point_category': 'tax_panic',
            'sequence_stage': 2,
            'last_contact_date': datetime.utcnow() - timedelta(days=8),
            'response_received': False
        },
        {
            'id': 3,
            'name': 'Bob Wilson',
            'platform': 'linkedin',
            'pain_point_category': 'scaling',
            'sequence_stage': 3,
            'last_contact_date': datetime.utcnow() - timedelta(days=15),
            'response_received': False
        }
    ]

    print("Follow-up Engine Demo")
    print("=" * 60)

    for lead in test_leads:
        print(f"\nLead: {lead['name']}")
        print("-" * 40)
        print(engine.get_sequence_summary(lead))

        is_due, followup_type = engine.is_followup_due(lead)
        if is_due:
            print(f"\nFollow-up DUE: {followup_type}")
            message = engine.generate_followup_message(lead, followup_type)
            if message and message.get('message_content'):
                print(f"\nMessage Preview:")
                print(message['message_content'][:200] + "...")


if __name__ == "__main__":
    main()
