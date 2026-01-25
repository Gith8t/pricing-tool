"""
Database models for Meridian Lead Finder
SQLite database with SQLAlchemy ORM
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import enum

Base = declarative_base()


class Platform(enum.Enum):
    BIGGERPOCKETS = "biggerpockets"
    REDDIT = "reddit"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"
    GOOGLE_ALERTS = "google_alerts"
    OTHER = "other"


class LeadStatus(enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    REPLIED = "replied"
    CALL_SCHEDULED = "call_scheduled"
    PROPOSAL = "proposal"
    WON = "won"
    LOST = "lost"


class PainPointCategory(enum.Enum):
    MESS = "mess"  # Behind, disaster, cleanup, catch up
    SCALING = "scaling"  # Outgrew, too many properties, growing portfolio
    SOFTWARE = "software"  # QuickBooks, AppFolio, integration issues
    TAX_PANIC = "tax_panic"  # Tax season, CPA needs, deadlines
    FIRING = "firing"  # CPA dropped, accountant retired, looking for new
    DIY_TIRED = "diy_tired"  # Doing it myself, spouse does books
    COMPLIANCE = "compliance"  # IRS letter, audit, penalty, notices
    UNKNOWN = "unknown"


class MessageType(enum.Enum):
    INITIAL = "initial"
    FOLLOWUP_1 = "followup_1"
    FOLLOWUP_2 = "followup_2"
    FOLLOWUP_3 = "followup_3"
    NEWSLETTER = "newsletter"


class Lead(Base):
    """Main leads table"""
    __tablename__ = 'leads'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    platform = Column(String(50), nullable=False)
    platform_username = Column(String(255), nullable=True)
    post_url = Column(Text, nullable=True)
    post_content = Column(Text, nullable=True)
    post_date = Column(DateTime, nullable=True)
    keyword_matched = Column(String(255), nullable=True)

    # Pain point and scoring
    pain_point_category = Column(String(50), nullable=True)
    pain_point_categories = Column(Text, nullable=True)  # JSON list of multiple categories
    lead_score = Column(Integer, default=0)
    score_reasoning = Column(Text, nullable=True)

    # Portfolio info
    portfolio_size_estimate = Column(String(50), nullable=True)
    units_mentioned = Column(Integer, nullable=True)

    # Location
    location = Column(String(255), nullable=True)
    is_minnesota = Column(Boolean, default=False)
    is_midwest = Column(Boolean, default=False)

    # Engagement metrics
    upvotes = Column(Integer, default=0)
    replies = Column(Integer, default=0)
    subreddit = Column(String(100), nullable=True)

    # Status tracking
    status = Column(String(50), default='new')
    date_found = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    notes = Column(Text, nullable=True)

    # Follow-up tracking
    last_contact_date = Column(DateTime, nullable=True)
    sequence_stage = Column(Integer, default=0)
    response_received = Column(Boolean, default=False)

    # LinkedIn specific
    title = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)
    connection_degree = Column(String(10), nullable=True)

    # Relationships
    outreach_messages = relationship("Outreach", back_populates="lead", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Lead(id={self.id}, name='{self.name}', platform='{self.platform}', score={self.lead_score})>"

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'platform': self.platform,
            'platform_username': self.platform_username,
            'post_url': self.post_url,
            'post_content': self.post_content[:200] + '...' if self.post_content and len(self.post_content) > 200 else self.post_content,
            'pain_point_category': self.pain_point_category,
            'lead_score': self.lead_score,
            'portfolio_size_estimate': self.portfolio_size_estimate,
            'location': self.location,
            'status': self.status,
            'date_found': self.date_found.isoformat() if self.date_found else None,
            'sequence_stage': self.sequence_stage,
        }


class Outreach(Base):
    """Outreach messages sent to leads"""
    __tablename__ = 'outreach'

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey('leads.id'), nullable=False)
    message_type = Column(String(50), nullable=False)
    message_content = Column(Text, nullable=True)
    subject_line = Column(String(255), nullable=True)
    date_sent = Column(DateTime, nullable=True)
    date_created = Column(DateTime, default=datetime.utcnow)
    response_received = Column(Boolean, default=False)
    response_content = Column(Text, nullable=True)
    response_date = Column(DateTime, nullable=True)

    # Relationship
    lead = relationship("Lead", back_populates="outreach_messages")

    def __repr__(self):
        return f"<Outreach(id={self.id}, lead_id={self.lead_id}, type='{self.message_type}')>"


class DailyDigest(Base):
    """Daily summary statistics"""
    __tablename__ = 'daily_digest'

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, default=datetime.utcnow)
    new_leads_count = Column(Integer, default=0)
    high_priority_leads = Column(Integer, default=0)  # score 70+
    followups_due = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    responses_received = Column(Integer, default=0)

    # Breakdown by platform
    leads_biggerpockets = Column(Integer, default=0)
    leads_reddit = Column(Integer, default=0)
    leads_linkedin = Column(Integer, default=0)
    leads_facebook = Column(Integer, default=0)
    leads_google_alerts = Column(Integer, default=0)

    # Breakdown by pain point
    leads_mess = Column(Integer, default=0)
    leads_scaling = Column(Integer, default=0)
    leads_software = Column(Integer, default=0)
    leads_tax_panic = Column(Integer, default=0)
    leads_firing = Column(Integer, default=0)
    leads_diy_tired = Column(Integer, default=0)
    leads_compliance = Column(Integer, default=0)

    def __repr__(self):
        return f"<DailyDigest(date={self.date}, new_leads={self.new_leads_count})>"


class ScrapingLog(Base):
    """Track scraping runs for deduplication"""
    __tablename__ = 'scraping_log'

    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String(50), nullable=False)
    source = Column(String(255), nullable=True)  # subreddit, forum, etc.
    last_scraped = Column(DateTime, default=datetime.utcnow)
    posts_found = Column(Integer, default=0)
    new_leads = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)

    def __repr__(self):
        return f"<ScrapingLog(platform='{self.platform}', source='{self.source}')>"


def init_db(db_path="meridian_leads.db"):
    """Initialize the database and create all tables"""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session(db_path="meridian_leads.db"):
    """Get a database session"""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Session = sessionmaker(bind=engine)
    return Session()
