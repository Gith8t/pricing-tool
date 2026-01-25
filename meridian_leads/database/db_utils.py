"""
Database utility functions for Meridian Lead Finder
"""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy import func, and_, or_
from sqlalchemy.orm import Session
import json

from .models import Lead, Outreach, DailyDigest, ScrapingLog, init_db, get_session


class LeadDatabase:
    """Database operations for lead management"""

    def __init__(self, db_path: str = "meridian_leads.db"):
        self.db_path = db_path
        init_db(db_path)
        self.session = get_session(db_path)

    def close(self):
        """Close the database session"""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # ==================== LEAD OPERATIONS ====================

    def add_lead(self, lead_data: Dict[str, Any]) -> Optional[Lead]:
        """Add a new lead if not already exists (by post_url or platform_username)"""
        # Check for duplicate
        existing = None
        if lead_data.get('post_url'):
            existing = self.session.query(Lead).filter_by(post_url=lead_data['post_url']).first()
        elif lead_data.get('platform_username') and lead_data.get('platform'):
            existing = self.session.query(Lead).filter_by(
                platform_username=lead_data['platform_username'],
                platform=lead_data['platform']
            ).first()

        if existing:
            return None  # Lead already exists

        lead = Lead(**lead_data)
        self.session.add(lead)
        self.session.commit()
        return lead

    def add_leads_batch(self, leads_data: List[Dict[str, Any]]) -> int:
        """Add multiple leads, returns count of new leads added"""
        added = 0
        for lead_data in leads_data:
            if self.add_lead(lead_data):
                added += 1
        return added

    def get_lead(self, lead_id: int) -> Optional[Lead]:
        """Get a lead by ID"""
        return self.session.query(Lead).filter_by(id=lead_id).first()

    def get_lead_by_url(self, post_url: str) -> Optional[Lead]:
        """Get a lead by post URL"""
        return self.session.query(Lead).filter_by(post_url=post_url).first()

    def update_lead(self, lead_id: int, updates: Dict[str, Any]) -> Optional[Lead]:
        """Update a lead's fields"""
        lead = self.get_lead(lead_id)
        if lead:
            for key, value in updates.items():
                if hasattr(lead, key):
                    setattr(lead, key, value)
            self.session.commit()
        return lead

    def update_lead_status(self, lead_id: int, status: str) -> Optional[Lead]:
        """Update a lead's status"""
        return self.update_lead(lead_id, {'status': status})

    def get_all_leads(self, limit: int = None) -> List[Lead]:
        """Get all leads"""
        query = self.session.query(Lead).order_by(Lead.lead_score.desc())
        if limit:
            query = query.limit(limit)
        return query.all()

    def get_leads_by_platform(self, platform: str) -> List[Lead]:
        """Get leads from a specific platform"""
        return self.session.query(Lead).filter_by(platform=platform).order_by(Lead.lead_score.desc()).all()

    def get_leads_by_status(self, status: str) -> List[Lead]:
        """Get leads with a specific status"""
        return self.session.query(Lead).filter_by(status=status).order_by(Lead.lead_score.desc()).all()

    def get_leads_by_score_range(self, min_score: int, max_score: int = 100) -> List[Lead]:
        """Get leads within a score range"""
        return self.session.query(Lead).filter(
            and_(Lead.lead_score >= min_score, Lead.lead_score <= max_score)
        ).order_by(Lead.lead_score.desc()).all()

    def get_high_priority_leads(self, min_score: int = 70) -> List[Lead]:
        """Get high priority leads (score >= min_score)"""
        return self.get_leads_by_score_range(min_score, 100)

    def get_new_leads_today(self) -> List[Lead]:
        """Get leads found today"""
        today = datetime.utcnow().date()
        return self.session.query(Lead).filter(
            func.date(Lead.date_found) == today
        ).order_by(Lead.lead_score.desc()).all()

    def get_leads_by_pain_point(self, pain_point: str) -> List[Lead]:
        """Get leads with a specific pain point"""
        return self.session.query(Lead).filter(
            or_(
                Lead.pain_point_category == pain_point,
                Lead.pain_point_categories.like(f'%{pain_point}%')
            )
        ).order_by(Lead.lead_score.desc()).all()

    def search_leads(self, query: str) -> List[Lead]:
        """Search leads by name, content, or notes"""
        search = f"%{query}%"
        return self.session.query(Lead).filter(
            or_(
                Lead.name.ilike(search),
                Lead.post_content.ilike(search),
                Lead.notes.ilike(search),
                Lead.platform_username.ilike(search)
            )
        ).order_by(Lead.lead_score.desc()).all()

    # ==================== OUTREACH OPERATIONS ====================

    def add_outreach(self, lead_id: int, message_type: str, message_content: str,
                     subject_line: str = None) -> Outreach:
        """Add an outreach message for a lead"""
        outreach = Outreach(
            lead_id=lead_id,
            message_type=message_type,
            message_content=message_content,
            subject_line=subject_line
        )
        self.session.add(outreach)
        self.session.commit()
        return outreach

    def mark_outreach_sent(self, outreach_id: int) -> Optional[Outreach]:
        """Mark an outreach message as sent"""
        outreach = self.session.query(Outreach).filter_by(id=outreach_id).first()
        if outreach:
            outreach.date_sent = datetime.utcnow()
            # Update lead's last contact date and sequence stage
            lead = self.get_lead(outreach.lead_id)
            if lead:
                lead.last_contact_date = datetime.utcnow()
                lead.sequence_stage = self._get_sequence_stage(outreach.message_type)
                if lead.status == 'new':
                    lead.status = 'contacted'
            self.session.commit()
        return outreach

    def _get_sequence_stage(self, message_type: str) -> int:
        """Get sequence stage number from message type"""
        stages = {
            'initial': 1,
            'followup_1': 2,
            'followup_2': 3,
            'followup_3': 4,
            'newsletter': 5
        }
        return stages.get(message_type, 0)

    def record_response(self, lead_id: int, response_content: str = None) -> Optional[Lead]:
        """Record that a response was received from a lead"""
        lead = self.get_lead(lead_id)
        if lead:
            lead.response_received = True
            lead.status = 'replied'
            # Update the most recent outreach
            latest_outreach = self.session.query(Outreach).filter_by(
                lead_id=lead_id
            ).order_by(Outreach.date_created.desc()).first()
            if latest_outreach:
                latest_outreach.response_received = True
                latest_outreach.response_content = response_content
                latest_outreach.response_date = datetime.utcnow()
            self.session.commit()
        return lead

    def get_outreach_history(self, lead_id: int) -> List[Outreach]:
        """Get all outreach messages for a lead"""
        return self.session.query(Outreach).filter_by(lead_id=lead_id).order_by(Outreach.date_created).all()

    # ==================== FOLLOW-UP OPERATIONS ====================

    def get_followups_due(self, days_since_contact: int = 3) -> List[Lead]:
        """Get leads that need follow-up (contacted but no response, and enough days passed)"""
        cutoff = datetime.utcnow() - timedelta(days=days_since_contact)
        return self.session.query(Lead).filter(
            and_(
                Lead.status == 'contacted',
                Lead.response_received == False,
                Lead.last_contact_date <= cutoff,
                Lead.sequence_stage < 4  # Haven't completed all follow-ups
            )
        ).order_by(Lead.lead_score.desc()).all()

    def get_followups_due_today(self) -> List[Dict[str, Any]]:
        """Get all follow-ups due today with their type"""
        followups = []

        # Day 3 follow-ups (initial sent 3+ days ago, sequence_stage = 1)
        day3_cutoff = datetime.utcnow() - timedelta(days=3)
        day3_leads = self.session.query(Lead).filter(
            and_(
                Lead.response_received == False,
                Lead.sequence_stage == 1,
                Lead.last_contact_date <= day3_cutoff
            )
        ).all()
        for lead in day3_leads:
            followups.append({'lead': lead, 'type': 'followup_1', 'days_since': 3})

        # Day 7 follow-ups (followup_1 sent 4+ days ago, sequence_stage = 2)
        day7_cutoff = datetime.utcnow() - timedelta(days=7)
        day7_leads = self.session.query(Lead).filter(
            and_(
                Lead.response_received == False,
                Lead.sequence_stage == 2,
                Lead.last_contact_date <= day7_cutoff - timedelta(days=3)
            )
        ).all()
        for lead in day7_leads:
            followups.append({'lead': lead, 'type': 'followup_2', 'days_since': 7})

        # Day 14 follow-ups (followup_2 sent 7+ days ago, sequence_stage = 3)
        day14_cutoff = datetime.utcnow() - timedelta(days=14)
        day14_leads = self.session.query(Lead).filter(
            and_(
                Lead.response_received == False,
                Lead.sequence_stage == 3,
                Lead.last_contact_date <= day14_cutoff - timedelta(days=7)
            )
        ).all()
        for lead in day14_leads:
            followups.append({'lead': lead, 'type': 'followup_3', 'days_since': 14})

        # Day 30 - add to newsletter (followup_3 sent 16+ days ago, sequence_stage = 4)
        day30_cutoff = datetime.utcnow() - timedelta(days=30)
        day30_leads = self.session.query(Lead).filter(
            and_(
                Lead.response_received == False,
                Lead.sequence_stage == 4,
                Lead.last_contact_date <= day30_cutoff - timedelta(days=14)
            )
        ).all()
        for lead in day30_leads:
            followups.append({'lead': lead, 'type': 'newsletter', 'days_since': 30})

        return followups

    # ==================== STATISTICS & REPORTING ====================

    def get_stats(self) -> Dict[str, Any]:
        """Get overall statistics"""
        total = self.session.query(Lead).count()
        by_status = {}
        for status in ['new', 'contacted', 'replied', 'call_scheduled', 'proposal', 'won', 'lost']:
            by_status[status] = self.session.query(Lead).filter_by(status=status).count()

        by_platform = {}
        for platform in ['biggerpockets', 'reddit', 'linkedin', 'facebook', 'google_alerts', 'other']:
            by_platform[platform] = self.session.query(Lead).filter_by(platform=platform).count()

        by_pain_point = {}
        for pp in ['mess', 'scaling', 'software', 'tax_panic', 'firing', 'diy_tired', 'compliance', 'unknown']:
            by_pain_point[pp] = self.session.query(Lead).filter_by(pain_point_category=pp).count()

        high_priority = self.session.query(Lead).filter(Lead.lead_score >= 70).count()
        avg_score = self.session.query(func.avg(Lead.lead_score)).scalar() or 0

        return {
            'total_leads': total,
            'by_status': by_status,
            'by_platform': by_platform,
            'by_pain_point': by_pain_point,
            'high_priority_count': high_priority,
            'average_score': round(avg_score, 1)
        }

    def get_daily_stats(self, date: datetime = None) -> Dict[str, Any]:
        """Get statistics for a specific day"""
        if date is None:
            date = datetime.utcnow()
        target_date = date.date()

        new_leads = self.session.query(Lead).filter(
            func.date(Lead.date_found) == target_date
        ).count()

        high_priority = self.session.query(Lead).filter(
            and_(
                func.date(Lead.date_found) == target_date,
                Lead.lead_score >= 70
            )
        ).count()

        messages_sent = self.session.query(Outreach).filter(
            func.date(Outreach.date_sent) == target_date
        ).count()

        responses = self.session.query(Outreach).filter(
            and_(
                func.date(Outreach.response_date) == target_date,
                Outreach.response_received == True
            )
        ).count()

        return {
            'date': target_date.isoformat(),
            'new_leads': new_leads,
            'high_priority': high_priority,
            'messages_sent': messages_sent,
            'responses_received': responses,
            'followups_due': len(self.get_followups_due_today())
        }

    def save_daily_digest(self) -> DailyDigest:
        """Save today's statistics to daily digest"""
        stats = self.get_daily_stats()
        overall = self.get_stats()

        digest = DailyDigest(
            new_leads_count=stats['new_leads'],
            high_priority_leads=stats['high_priority'],
            followups_due=stats['followups_due'],
            messages_sent=stats['messages_sent'],
            responses_received=stats['responses_received'],
            leads_biggerpockets=overall['by_platform'].get('biggerpockets', 0),
            leads_reddit=overall['by_platform'].get('reddit', 0),
            leads_linkedin=overall['by_platform'].get('linkedin', 0),
            leads_facebook=overall['by_platform'].get('facebook', 0),
            leads_google_alerts=overall['by_platform'].get('google_alerts', 0),
            leads_mess=overall['by_pain_point'].get('mess', 0),
            leads_scaling=overall['by_pain_point'].get('scaling', 0),
            leads_software=overall['by_pain_point'].get('software', 0),
            leads_tax_panic=overall['by_pain_point'].get('tax_panic', 0),
            leads_firing=overall['by_pain_point'].get('firing', 0),
            leads_diy_tired=overall['by_pain_point'].get('diy_tired', 0),
            leads_compliance=overall['by_pain_point'].get('compliance', 0)
        )

        self.session.add(digest)
        self.session.commit()
        return digest

    # ==================== SCRAPING LOG ====================

    def log_scraping_run(self, platform: str, source: str, posts_found: int,
                         new_leads: int, error_message: str = None) -> ScrapingLog:
        """Log a scraping run"""
        log = ScrapingLog(
            platform=platform,
            source=source,
            posts_found=posts_found,
            new_leads=new_leads,
            error_message=error_message
        )
        self.session.add(log)
        self.session.commit()
        return log

    def get_last_scrape_time(self, platform: str, source: str = None) -> Optional[datetime]:
        """Get the last time a platform/source was scraped"""
        query = self.session.query(ScrapingLog).filter_by(platform=platform)
        if source:
            query = query.filter_by(source=source)
        log = query.order_by(ScrapingLog.last_scraped.desc()).first()
        return log.last_scraped if log else None

    # ==================== EXPORT ====================

    def export_leads_csv(self, leads: List[Lead] = None) -> str:
        """Export leads to CSV format"""
        if leads is None:
            leads = self.get_all_leads()

        import csv
        import io

        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            'ID', 'Name', 'Email', 'Platform', 'Username', 'Post URL',
            'Pain Point', 'Score', 'Portfolio Size', 'Location', 'Status',
            'Date Found', 'Sequence Stage', 'Last Contact'
        ])

        # Data
        for lead in leads:
            writer.writerow([
                lead.id,
                lead.name or '',
                lead.email or '',
                lead.platform,
                lead.platform_username or '',
                lead.post_url or '',
                lead.pain_point_category or '',
                lead.lead_score,
                lead.portfolio_size_estimate or '',
                lead.location or '',
                lead.status,
                lead.date_found.strftime('%Y-%m-%d') if lead.date_found else '',
                lead.sequence_stage,
                lead.last_contact_date.strftime('%Y-%m-%d') if lead.last_contact_date else ''
            ])

        return output.getvalue()

    def export_outreach_queue_csv(self) -> str:
        """Export today's outreach queue to CSV"""
        import csv
        import io

        # Get new high-priority leads and follow-ups due
        new_high_priority = self.session.query(Lead).filter(
            and_(
                Lead.status == 'new',
                Lead.lead_score >= 70
            )
        ).all()

        followups = self.get_followups_due_today()

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            'Lead ID', 'Name', 'Platform', 'Score', 'Pain Point',
            'Action Type', 'Post URL', 'Content Snippet'
        ])

        # New leads needing initial outreach
        for lead in new_high_priority:
            snippet = lead.post_content[:100] + '...' if lead.post_content and len(lead.post_content) > 100 else lead.post_content
            writer.writerow([
                lead.id, lead.name or lead.platform_username, lead.platform,
                lead.lead_score, lead.pain_point_category, 'INITIAL',
                lead.post_url or '', snippet or ''
            ])

        # Follow-ups
        for followup in followups:
            lead = followup['lead']
            snippet = lead.post_content[:100] + '...' if lead.post_content and len(lead.post_content) > 100 else lead.post_content
            writer.writerow([
                lead.id, lead.name or lead.platform_username, lead.platform,
                lead.lead_score, lead.pain_point_category, followup['type'].upper(),
                lead.post_url or '', snippet or ''
            ])

        return output.getvalue()
