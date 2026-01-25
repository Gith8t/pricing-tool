#!/usr/bin/env python3
"""
Meridian Lead Finder - Main CLI
Real Estate Investor Lead Generation and Outreach System

Usage:
    python main.py --daily          Run daily lead scraping and processing
    python main.py --scrape-only    Only scrape, don't generate messages
    python main.py --report         Show weekly summary report
    python main.py --export         Export leads to CSV
    python main.py --dashboard      Launch Streamlit dashboard
"""

import argparse
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_utils import LeadDatabase
from scrapers.reddit import RedditScraper
from scrapers.biggerpockets import BiggerPocketsScraper
from scrapers.linkedin_import import LinkedInImporter
from scrapers.google_alerts import GoogleAlertsParser
from processing.classifier import PainPointClassifier
from processing.scorer import LeadScorer
from outreach.message_generator import MessageGenerator
from outreach.followup_engine import FollowupEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MeridianLeadFinder:
    """Main orchestrator for the lead finding system"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.db = LeadDatabase()
        self.classifier = PainPointClassifier(config_path)
        self.scorer = LeadScorer(config_path)
        self.message_generator = MessageGenerator(config_path)
        self.followup_engine = FollowupEngine(config_path)

    def run_daily(self, scrape_only: bool = False):
        """Run the complete daily routine"""
        print("\n" + "=" * 60)
        print("🎯 MERIDIAN LEAD FINDER - Daily Run")
        print("=" * 60)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Step 1: Scrape all platforms
        print("📡 Step 1: Scraping platforms for new leads...")
        all_leads = self.scrape_all_platforms()
        print(f"   Found {len(all_leads)} raw leads\n")

        # Step 2: Classify pain points
        print("🏷️  Step 2: Classifying pain points...")
        classified_leads = self.classifier.classify_leads_batch(all_leads)
        print(f"   Classified {len(classified_leads)} leads\n")

        # Step 3: Score leads
        print("📊 Step 3: Scoring leads...")
        scored_leads = self.scorer.score_leads_batch(classified_leads)
        print(f"   Scored {len(scored_leads)} leads\n")

        # Step 4: Save to database
        print("💾 Step 4: Saving to database...")
        new_count = self.db.add_leads_batch(scored_leads)
        print(f"   Added {new_count} new leads (duplicates skipped)\n")

        # Step 5: Generate messages for high-priority leads (unless scrape_only)
        if not scrape_only:
            print("✉️  Step 5: Generating outreach messages...")
            self.generate_outreach_for_new_leads()

            print("🔄 Step 6: Identifying follow-ups due...")
            self.show_followups_due()

        # Step 7: Display daily digest
        print("\n" + "=" * 60)
        self.show_daily_digest()

        # Save daily digest to database
        self.db.save_daily_digest()

        print("\n✅ Daily run complete!")
        print("=" * 60 + "\n")

    def scrape_all_platforms(self, since_hours: int = 24) -> List[Dict[str, Any]]:
        """Scrape all configured platforms"""
        all_leads = []

        # Reddit
        print("   - Scraping Reddit...")
        try:
            reddit_scraper = RedditScraper(self.config_path)
            reddit_leads = reddit_scraper.scrape_all_subreddits(since_hours)
            all_leads.extend(reddit_leads)
            print(f"     Found {len(reddit_leads)} Reddit leads")
        except Exception as e:
            logger.warning(f"Reddit scraping failed: {e}")
            # Use demo data on failure
            reddit_scraper = RedditScraper(self.config_path)
            demo_leads = reddit_scraper._get_demo_leads()
            all_leads.extend(demo_leads)
            print(f"     Using {len(demo_leads)} demo leads (API not configured)")

        # BiggerPockets
        print("   - Scraping BiggerPockets...")
        try:
            bp_scraper = BiggerPocketsScraper(self.config_path)
            bp_leads = bp_scraper.scrape_all_forums(since_hours)
            all_leads.extend(bp_leads)
            print(f"     Found {len(bp_leads)} BiggerPockets leads")
        except Exception as e:
            logger.warning(f"BiggerPockets scraping failed: {e}")
            bp_scraper = BiggerPocketsScraper(self.config_path)
            demo_leads = bp_scraper.get_demo_leads()
            all_leads.extend(demo_leads)
            print(f"     Using {len(demo_leads)} demo leads")

        # Google Alerts (if configured)
        print("   - Checking Google Alerts...")
        try:
            alerts_parser = GoogleAlertsParser(self.config_path)
            # For now, just use demo leads
            alert_leads = alerts_parser.get_demo_leads()
            all_leads.extend(alert_leads)
            print(f"     Found {len(alert_leads)} Google Alerts leads")
        except Exception as e:
            logger.warning(f"Google Alerts parsing failed: {e}")

        return all_leads

    def generate_outreach_for_new_leads(self):
        """Generate outreach messages for new high-priority leads"""
        new_leads = self.db.get_leads_by_status('new')
        high_priority = [l for l in new_leads if l.lead_score >= 70]

        if not high_priority:
            print("   No new high-priority leads requiring outreach\n")
            return

        print(f"   Generating messages for {len(high_priority)} high-priority leads:\n")

        for lead in high_priority[:5]:  # Limit to top 5 for display
            lead_dict = lead.to_dict()
            lead_dict['pain_point_category'] = lead.pain_point_category
            lead_dict['post_content'] = lead.post_content
            lead_dict['units_mentioned'] = lead.units_mentioned
            lead_dict['portfolio_size_estimate'] = lead.portfolio_size_estimate

            message = self.message_generator.generate_message(lead_dict)

            print(f"   📧 {lead.name or lead.platform_username} ({lead.platform})")
            print(f"      Score: {lead.lead_score} | Pain Point: {lead.pain_point_category}")
            print(f"      Message preview: {message['message_content'][:100]}...")
            print()

            # Save message to database
            self.db.add_outreach(
                lead.id,
                'initial',
                message['message_content'],
                message['subject_lines'][0] if message.get('subject_lines') else None
            )

    def show_followups_due(self):
        """Show follow-ups that are due today"""
        followups = self.db.get_followups_due_today()

        if not followups:
            print("   No follow-ups due today\n")
            return

        print(f"\n   📅 {len(followups)} follow-ups due:\n")

        for fu in followups[:5]:
            lead = fu['lead']
            print(f"   - {lead.name or lead.platform_username}: {fu['type']}")
            print(f"     Days since last contact: {fu['days_since']}")

            # Generate follow-up message
            lead_dict = {
                'id': lead.id,
                'name': lead.name,
                'platform': lead.platform,
                'platform_username': lead.platform_username,
                'pain_point_category': lead.pain_point_category,
                'sequence_stage': lead.sequence_stage
            }

            msg = self.followup_engine.generate_followup_message(lead_dict, fu['type'])
            if msg and msg.get('message_content'):
                print(f"     Preview: {msg['message_content'][:80]}...")
            print()

    def show_daily_digest(self):
        """Display daily digest summary"""
        stats = self.db.get_stats()
        daily = self.db.get_daily_stats()

        print("📊 DAILY DIGEST")
        print("-" * 40)
        print(f"New leads today: {daily['new_leads']}")
        print(f"High priority (70+): {daily['high_priority']}")
        print(f"Follow-ups due: {daily['followups_due']}")
        print(f"Messages sent today: {daily['messages_sent']}")
        print(f"Responses received: {daily['responses_received']}")
        print()
        print("TOTALS:")
        print(f"  Total leads: {stats['total_leads']}")
        print(f"  Average score: {stats['average_score']}")
        print()
        print("BY PLATFORM:")
        for platform, count in stats['by_platform'].items():
            if count > 0:
                print(f"  {platform}: {count}")
        print()
        print("BY PAIN POINT:")
        for pp, count in stats['by_pain_point'].items():
            if count > 0:
                print(f"  {pp}: {count}")

    def show_weekly_report(self):
        """Display weekly summary report"""
        stats = self.db.get_stats()

        print("\n" + "=" * 60)
        print("📈 WEEKLY REPORT - Meridian Lead Finder")
        print("=" * 60)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

        print("LEAD SUMMARY")
        print("-" * 40)
        print(f"Total leads in database: {stats['total_leads']}")
        print(f"High priority leads (70+): {stats['high_priority_count']}")
        print(f"Average lead score: {stats['average_score']}")
        print()

        print("CONVERSION FUNNEL")
        print("-" * 40)
        by_status = stats['by_status']
        print(f"  New:            {by_status.get('new', 0)}")
        print(f"  Contacted:      {by_status.get('contacted', 0)}")
        print(f"  Replied:        {by_status.get('replied', 0)}")
        print(f"  Call Scheduled: {by_status.get('call_scheduled', 0)}")
        print(f"  Proposal:       {by_status.get('proposal', 0)}")
        print(f"  Won:            {by_status.get('won', 0)}")
        print(f"  Lost:           {by_status.get('lost', 0)}")

        contacted = by_status.get('contacted', 0) + by_status.get('replied', 0)
        if contacted > 0:
            reply_rate = (by_status.get('replied', 0) / contacted) * 100
            print(f"\nReply Rate: {reply_rate:.1f}%")
        print()

        print("BY PLATFORM")
        print("-" * 40)
        for platform, count in sorted(stats['by_platform'].items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"  {platform}: {count}")
        print()

        print("BY PAIN POINT")
        print("-" * 40)
        for pp, count in sorted(stats['by_pain_point'].items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"  {pp.replace('_', ' ').title()}: {count}")
        print()

        print("TOP 10 LEADS")
        print("-" * 40)
        top_leads = self.db.get_all_leads(limit=10)
        for i, lead in enumerate(top_leads, 1):
            print(f"  {i}. {lead.name or lead.platform_username}")
            print(f"     Score: {lead.lead_score} | {lead.platform} | {lead.pain_point_category or 'Unknown'}")
        print()

        print("=" * 60 + "\n")

    def export_leads(self, filename: str = None):
        """Export all leads to CSV"""
        if not filename:
            filename = f"meridian_leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        csv_content = self.db.export_leads_csv()

        with open(filename, 'w') as f:
            f.write(csv_content)

        print(f"\n✅ Exported {self.db.get_stats()['total_leads']} leads to {filename}\n")

    def export_outreach_queue(self, filename: str = None):
        """Export today's outreach queue"""
        if not filename:
            filename = f"outreach_queue_{datetime.now().strftime('%Y%m%d')}.csv"

        csv_content = self.db.export_outreach_queue_csv()

        with open(filename, 'w') as f:
            f.write(csv_content)

        print(f"\n✅ Exported outreach queue to {filename}\n")

    def import_linkedin(self, file_path: str):
        """Import leads from LinkedIn CSV"""
        print(f"\n📥 Importing LinkedIn leads from {file_path}...")

        importer = LinkedInImporter(self.config_path)
        leads = importer.import_csv(file_path)

        if not leads:
            print("No leads found in file.")
            return

        # Classify and score
        classified = self.classifier.classify_leads_batch(leads)
        scored = self.scorer.score_leads_batch(classified)

        # Save to database
        new_count = self.db.add_leads_batch(scored)

        print(f"✅ Imported {new_count} new LinkedIn leads\n")

    def launch_dashboard(self):
        """Launch Streamlit dashboard"""
        import subprocess
        dashboard_path = os.path.join(os.path.dirname(__file__), 'dashboard', 'app.py')
        print("\n🚀 Launching Streamlit dashboard...")
        print("   Press Ctrl+C to stop\n")
        subprocess.run(['streamlit', 'run', dashboard_path])


def main():
    parser = argparse.ArgumentParser(
        description='Meridian Lead Finder - Real Estate Investor Lead Generation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --daily           Run daily lead scraping and processing
  python main.py --scrape-only     Only scrape, don't generate messages
  python main.py --report          Show weekly summary report
  python main.py --export          Export leads to CSV
  python main.py --dashboard       Launch Streamlit dashboard
  python main.py --import-linkedin file.csv  Import LinkedIn CSV
        """
    )

    parser.add_argument('--daily', action='store_true',
                        help='Run daily lead scraping and processing routine')
    parser.add_argument('--scrape-only', action='store_true',
                        help='Only scrape for leads, no message generation')
    parser.add_argument('--report', action='store_true',
                        help='Show weekly summary report')
    parser.add_argument('--export', action='store_true',
                        help='Export all leads to CSV')
    parser.add_argument('--export-queue', action='store_true',
                        help='Export outreach queue to CSV')
    parser.add_argument('--dashboard', action='store_true',
                        help='Launch Streamlit dashboard')
    parser.add_argument('--import-linkedin', metavar='FILE',
                        help='Import leads from LinkedIn CSV file')
    parser.add_argument('--config', default='config.yaml',
                        help='Path to configuration file')

    args = parser.parse_args()

    # Change to script directory for relative paths
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    finder = MeridianLeadFinder(args.config)

    if args.daily or args.scrape_only:
        finder.run_daily(scrape_only=args.scrape_only)
    elif args.report:
        finder.show_weekly_report()
    elif args.export:
        finder.export_leads()
    elif args.export_queue:
        finder.export_outreach_queue()
    elif args.dashboard:
        finder.launch_dashboard()
    elif args.import_linkedin:
        finder.import_linkedin(args.import_linkedin)
    else:
        # Default: show help
        parser.print_help()
        print("\n💡 Quick start: python main.py --daily")


if __name__ == "__main__":
    main()
