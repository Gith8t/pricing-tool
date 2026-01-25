"""
Streamlit Dashboard for Meridian Lead Finder
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db_utils import LeadDatabase
from processing.classifier import PainPointClassifier
from processing.scorer import LeadScorer
from outreach.message_generator import MessageGenerator
from outreach.followup_engine import FollowupEngine

# Page config
st.set_page_config(
    page_title="Meridian Lead Finder",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize components
@st.cache_resource
def get_database():
    return LeadDatabase()

@st.cache_resource
def get_message_generator():
    return MessageGenerator()

@st.cache_resource
def get_followup_engine():
    return FollowupEngine()


def main():
    st.title("🎯 Meridian Lead Finder")
    st.caption("Real Estate Investor Lead Management System")

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["📊 Dashboard", "🔍 All Leads", "📧 Outreach Queue", "📈 Reports", "⚙️ Settings"]
    )

    db = get_database()

    if page == "📊 Dashboard":
        show_dashboard(db)
    elif page == "🔍 All Leads":
        show_all_leads(db)
    elif page == "📧 Outreach Queue":
        show_outreach_queue(db)
    elif page == "📈 Reports":
        show_reports(db)
    elif page == "⚙️ Settings":
        show_settings()


def show_dashboard(db: LeadDatabase):
    """Show main dashboard"""
    st.header("Daily Dashboard")

    # Get stats
    stats = db.get_stats()
    daily_stats = db.get_daily_stats()

    # Top metrics
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Leads", stats['total_leads'])
    with col2:
        st.metric("New Today", daily_stats['new_leads'])
    with col3:
        st.metric("High Priority (70+)", stats['high_priority_count'])
    with col4:
        st.metric("Follow-ups Due", daily_stats['followups_due'])
    with col5:
        st.metric("Avg Score", f"{stats['average_score']:.0f}")

    st.divider()

    # Two columns for different views
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("🔥 High Priority Leads (Score 70+)")
        high_priority = db.get_high_priority_leads(min_score=70)

        if high_priority:
            for lead in high_priority[:5]:
                with st.expander(f"**{lead.name or lead.platform_username}** - Score: {lead.lead_score}"):
                    st.write(f"**Platform:** {lead.platform}")
                    st.write(f"**Pain Point:** {lead.pain_point_category or 'Unknown'}")
                    st.write(f"**Status:** {lead.status}")
                    if lead.post_content:
                        st.write(f"**Content:** {lead.post_content[:200]}...")
                    if lead.post_url:
                        st.markdown(f"[View Original Post]({lead.post_url})")

                    # Generate message button
                    if st.button(f"Generate Message", key=f"gen_msg_{lead.id}"):
                        generator = get_message_generator()
                        msg = generator.generate_message(lead.to_dict())
                        st.text_area("Message", msg['message_content'], height=200, key=f"msg_{lead.id}")
        else:
            st.info("No high priority leads found yet.")

    with col_right:
        st.subheader("📅 Follow-ups Due Today")
        followups = db.get_followups_due_today()

        if followups:
            for fu in followups[:5]:
                lead = fu['lead']
                with st.expander(f"**{lead.name or lead.platform_username}** - {fu['type']}"):
                    st.write(f"**Platform:** {lead.platform}")
                    st.write(f"**Days since contact:** {fu['days_since']}")

                    # Generate follow-up button
                    if st.button(f"Generate Follow-up", key=f"gen_fu_{lead.id}"):
                        engine = get_followup_engine()
                        msg = engine.generate_followup_message(lead.to_dict(), fu['type'])
                        if msg and msg.get('message_content'):
                            st.text_area("Follow-up Message", msg['message_content'], height=150, key=f"fu_msg_{lead.id}")
        else:
            st.info("No follow-ups due today.")

    st.divider()

    # Stats by platform and pain point
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Leads by Platform")
        platform_data = stats['by_platform']
        if any(platform_data.values()):
            df = pd.DataFrame([
                {"Platform": k, "Count": v}
                for k, v in platform_data.items() if v > 0
            ])
            st.bar_chart(df.set_index("Platform"))
        else:
            st.info("No platform data yet.")

    with col2:
        st.subheader("Leads by Pain Point")
        pain_point_data = stats['by_pain_point']
        if any(pain_point_data.values()):
            df = pd.DataFrame([
                {"Pain Point": k.replace('_', ' ').title(), "Count": v}
                for k, v in pain_point_data.items() if v > 0
            ])
            st.bar_chart(df.set_index("Pain Point"))
        else:
            st.info("No pain point data yet.")


def show_all_leads(db: LeadDatabase):
    """Show all leads with filtering"""
    st.header("All Leads")

    # Filters
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        platform_filter = st.selectbox(
            "Platform",
            ["All", "reddit", "biggerpockets", "linkedin", "facebook", "google_alerts"]
        )
    with col2:
        status_filter = st.selectbox(
            "Status",
            ["All", "new", "contacted", "replied", "call_scheduled", "proposal", "won", "lost"]
        )
    with col3:
        pain_point_filter = st.selectbox(
            "Pain Point",
            ["All", "mess", "scaling", "software", "tax_panic", "firing", "diy_tired", "compliance"]
        )
    with col4:
        min_score = st.slider("Minimum Score", 0, 100, 0)

    # Search
    search_query = st.text_input("🔍 Search leads", placeholder="Search by name, content, or notes...")

    # Get leads with filters
    if search_query:
        leads = db.search_leads(search_query)
    elif platform_filter != "All":
        leads = db.get_leads_by_platform(platform_filter)
    elif status_filter != "All":
        leads = db.get_leads_by_status(status_filter)
    elif pain_point_filter != "All":
        leads = db.get_leads_by_pain_point(pain_point_filter)
    else:
        leads = db.get_all_leads()

    # Apply score filter
    if min_score > 0:
        leads = [l for l in leads if l.lead_score >= min_score]

    # Display leads
    st.write(f"**Showing {len(leads)} leads**")

    if leads:
        # Convert to dataframe for display
        data = []
        for lead in leads:
            data.append({
                'ID': lead.id,
                'Name': lead.name or lead.platform_username,
                'Platform': lead.platform,
                'Score': lead.lead_score,
                'Pain Point': lead.pain_point_category or '-',
                'Status': lead.status,
                'Location': lead.location or '-',
                'Date Found': lead.date_found.strftime('%Y-%m-%d') if lead.date_found else '-'
            })

        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)

        # Export button
        csv = db.export_leads_csv(leads)
        st.download_button(
            "📥 Export to CSV",
            csv,
            "meridian_leads.csv",
            "text/csv",
            key='download-all-leads'
        )
    else:
        st.info("No leads found matching the criteria.")


def show_outreach_queue(db: LeadDatabase):
    """Show outreach queue"""
    st.header("Outreach Queue")

    tab1, tab2 = st.tabs(["📮 New Leads to Contact", "🔄 Follow-ups Due"])

    with tab1:
        st.subheader("New High-Priority Leads (Score 70+)")

        new_leads = db.get_leads_by_status('new')
        high_priority_new = [l for l in new_leads if l.lead_score >= 70]

        if high_priority_new:
            for lead in high_priority_new:
                with st.container():
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.markdown(f"### {lead.name or lead.platform_username}")
                        st.write(f"**Platform:** {lead.platform} | **Score:** {lead.lead_score} | **Pain Point:** {lead.pain_point_category}")
                        if lead.post_content:
                            st.write(f"*{lead.post_content[:200]}...*")

                    with col2:
                        if st.button("Generate Message", key=f"new_{lead.id}"):
                            generator = get_message_generator()
                            msg = generator.generate_message(lead.to_dict())
                            st.session_state[f'message_{lead.id}'] = msg['message_content']

                    # Show generated message if exists
                    if f'message_{lead.id}' in st.session_state:
                        message = st.text_area(
                            "Message to send:",
                            st.session_state[f'message_{lead.id}'],
                            height=200,
                            key=f"msg_area_{lead.id}"
                        )
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("📋 Copy to Clipboard", key=f"copy_{lead.id}"):
                                st.code(message)
                                st.success("Message ready to copy!")
                        with col_b:
                            if st.button("✅ Mark as Sent", key=f"sent_{lead.id}"):
                                db.update_lead_status(lead.id, 'contacted')
                                db.update_lead(lead.id, {
                                    'last_contact_date': datetime.utcnow(),
                                    'sequence_stage': 1
                                })
                                st.success("Marked as contacted!")
                                st.rerun()

                    st.divider()
        else:
            st.info("No new high-priority leads to contact.")

    with tab2:
        st.subheader("Follow-ups Due Today")

        followups = db.get_followups_due_today()

        if followups:
            for fu in followups:
                lead = fu['lead']
                with st.container():
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.markdown(f"### {lead.name or lead.platform_username}")
                        st.write(f"**Type:** {fu['type']} | **Days since contact:** {fu['days_since']}")

                    with col2:
                        if st.button("Generate Follow-up", key=f"fu_{lead.id}"):
                            engine = get_followup_engine()
                            msg = engine.generate_followup_message(lead.to_dict(), fu['type'])
                            if msg and msg.get('message_content'):
                                st.session_state[f'followup_{lead.id}'] = msg['message_content']

                    if f'followup_{lead.id}' in st.session_state:
                        message = st.text_area(
                            "Follow-up message:",
                            st.session_state[f'followup_{lead.id}'],
                            height=150,
                            key=f"fu_area_{lead.id}"
                        )
                        if st.button("✅ Mark as Sent", key=f"fu_sent_{lead.id}"):
                            next_stage = lead.sequence_stage + 1
                            db.update_lead(lead.id, {
                                'last_contact_date': datetime.utcnow(),
                                'sequence_stage': next_stage
                            })
                            st.success("Follow-up marked as sent!")
                            st.rerun()

                    st.divider()
        else:
            st.info("No follow-ups due today.")


def show_reports(db: LeadDatabase):
    """Show reports and analytics"""
    st.header("Reports & Analytics")

    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", datetime.now() - timedelta(days=7))
    with col2:
        end_date = st.date_input("End Date", datetime.now())

    stats = db.get_stats()

    # Summary metrics
    st.subheader("Overall Summary")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Leads", stats['total_leads'])
    with col2:
        contacted = stats['by_status'].get('contacted', 0) + stats['by_status'].get('replied', 0)
        st.metric("Contacted", contacted)
    with col3:
        replied = stats['by_status'].get('replied', 0)
        st.metric("Replied", replied)
    with col4:
        if contacted > 0:
            response_rate = (replied / contacted) * 100
            st.metric("Response Rate", f"{response_rate:.1f}%")
        else:
            st.metric("Response Rate", "N/A")

    st.divider()

    # Conversion funnel
    st.subheader("Conversion Funnel")
    funnel_data = {
        'Stage': ['New', 'Contacted', 'Replied', 'Call Scheduled', 'Proposal', 'Won'],
        'Count': [
            stats['by_status'].get('new', 0),
            stats['by_status'].get('contacted', 0),
            stats['by_status'].get('replied', 0),
            stats['by_status'].get('call_scheduled', 0),
            stats['by_status'].get('proposal', 0),
            stats['by_status'].get('won', 0)
        ]
    }
    df_funnel = pd.DataFrame(funnel_data)
    st.bar_chart(df_funnel.set_index('Stage'))

    st.divider()

    # Top leads table
    st.subheader("Top 10 Leads by Score")
    top_leads = db.get_all_leads(limit=10)
    if top_leads:
        data = []
        for lead in top_leads:
            data.append({
                'Name': lead.name or lead.platform_username,
                'Platform': lead.platform,
                'Score': lead.lead_score,
                'Pain Point': lead.pain_point_category or '-',
                'Status': lead.status
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)

    # Export options
    st.divider()
    st.subheader("Export Data")

    col1, col2 = st.columns(2)
    with col1:
        csv_all = db.export_leads_csv()
        st.download_button(
            "📥 Export All Leads (CSV)",
            csv_all,
            "all_leads.csv",
            "text/csv"
        )
    with col2:
        csv_queue = db.export_outreach_queue_csv()
        st.download_button(
            "📥 Export Outreach Queue (CSV)",
            csv_queue,
            "outreach_queue.csv",
            "text/csv"
        )


def show_settings():
    """Show settings page"""
    st.header("Settings")

    st.subheader("Company Information")
    st.info("Edit config.yaml to update company information")

    with st.expander("View Current Configuration"):
        try:
            with open(Path(__file__).parent.parent / "config.yaml", "r") as f:
                st.code(f.read(), language="yaml")
        except FileNotFoundError:
            st.warning("config.yaml not found")

    st.divider()

    st.subheader("Database Management")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Refresh Database Connection"):
            st.cache_resource.clear()
            st.success("Database connection refreshed!")

    with col2:
        if st.button("💾 Create Database Backup"):
            # Simple backup by exporting all data
            db = get_database()
            backup_csv = db.export_leads_csv()
            st.download_button(
                "Download Backup",
                backup_csv,
                f"meridian_backup_{datetime.now().strftime('%Y%m%d')}.csv",
                "text/csv"
            )

    st.divider()

    st.subheader("API Keys Status")
    st.warning("Check config.yaml for API key configuration")

    st.markdown("""
    ### Required API Keys:
    - **Reddit (PRAW)**: Required for Reddit scraping
      - Get credentials at: https://www.reddit.com/prefs/apps

    ### Optional Integrations:
    - **Google Alerts**: Configure IMAP for email parsing
    - **LinkedIn**: Uses CSV import (no API key needed)
    """)


if __name__ == "__main__":
    main()
