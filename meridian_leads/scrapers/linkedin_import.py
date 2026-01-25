"""
LinkedIn Sales Navigator CSV Importer for Meridian Lead Finder
Parses exported CSV files from LinkedIn Sales Navigator
"""

import csv
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
import yaml
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LinkedInImporter:
    """Import and parse LinkedIn Sales Navigator CSV exports"""

    # Common column name variations
    COLUMN_MAPPINGS = {
        'first_name': ['first name', 'firstname', 'first_name', 'given name'],
        'last_name': ['last name', 'lastname', 'last_name', 'surname', 'family name'],
        'full_name': ['full name', 'name', 'fullname', 'member name'],
        'title': ['title', 'job title', 'position', 'headline', 'current position'],
        'company': ['company', 'company name', 'organization', 'current company', 'employer'],
        'location': ['location', 'geography', 'region', 'city', 'state'],
        'connection_degree': ['connection', 'degree', 'connection degree', 'network distance'],
        'email': ['email', 'email address', 'e-mail'],
        'linkedin_url': ['linkedin url', 'profile url', 'url', 'linkedin profile', 'profile link'],
        'industry': ['industry', 'sector'],
        'company_size': ['company size', 'employees', 'company headcount'],
    }

    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.target_titles = self._get_target_titles()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}

    def _get_target_titles(self) -> List[str]:
        """Get list of target titles to flag"""
        default_titles = [
            'investor', 'landlord', 'property manager', 'real estate',
            'portfolio manager', 'property owner', 'rental', 'asset manager',
            'real estate investor', 'rei', 'multifamily', 'property management'
        ]
        return self.config.get('platforms', {}).get('linkedin', {}).get('target_titles', default_titles)

    def _normalize_column_name(self, column: str) -> Optional[str]:
        """Normalize a column name to our standard naming"""
        column_lower = column.lower().strip()
        for standard_name, variations in self.COLUMN_MAPPINGS.items():
            if column_lower in variations:
                return standard_name
        return None

    def _detect_columns(self, headers: List[str]) -> Dict[str, int]:
        """Detect which columns are in the CSV and their indices"""
        column_indices = {}
        for i, header in enumerate(headers):
            normalized = self._normalize_column_name(header)
            if normalized:
                column_indices[normalized] = i
            else:
                # Store unknown columns with original name
                column_indices[header.lower().strip()] = i
        return column_indices

    def _is_target_title(self, title: str) -> bool:
        """Check if a title matches our target criteria"""
        if not title:
            return False
        title_lower = title.lower()
        return any(target in title_lower for target in self.target_titles)

    def _extract_location_info(self, location: str) -> Dict[str, Any]:
        """Extract location information"""
        info = {
            'location': location,
            'is_minnesota': False,
            'is_midwest': False
        }

        if not location:
            return info

        location_lower = location.lower()

        # Check for Minnesota
        mn_patterns = ['minnesota', 'minneapolis', 'st. paul', 'saint paul',
                       'twin cities', 'brooklyn park', 'mn']
        for pattern in mn_patterns:
            if pattern in location_lower:
                info['is_minnesota'] = True
                info['is_midwest'] = True
                return info

        # Check for Midwest
        midwest_states = ['wisconsin', 'iowa', 'north dakota', 'south dakota',
                          'illinois', 'michigan', 'indiana', 'ohio', 'wi', 'ia',
                          'nd', 'sd', 'il', 'mi', 'in', 'oh']
        for state in midwest_states:
            if state in location_lower:
                info['is_midwest'] = True
                return info

        return info

    def _estimate_portfolio_from_title(self, title: str, company: str) -> Dict[str, Any]:
        """Try to estimate portfolio size from title/company"""
        info = {
            'portfolio_size_estimate': None,
            'units_mentioned': None
        }

        text = f"{title or ''} {company or ''}".lower()

        # Look for unit/property counts
        patterns = [
            r'(\d+)\s*(?:units?|doors?|properties)',
            r'(\d+)\+?\s*(?:unit|property)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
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

        # Keywords that suggest size
        if any(word in text for word in ['portfolio', 'multiple', 'several properties', 'syndication']):
            info['portfolio_size_estimate'] = 'large'
        elif any(word in text for word in ['llc', 'investments', 'holdings']):
            info['portfolio_size_estimate'] = 'medium'

        return info

    def import_csv(self, file_path: str, filter_target_titles: bool = True) -> List[Dict[str, Any]]:
        """
        Import leads from a LinkedIn CSV export

        Args:
            file_path: Path to the CSV file
            filter_target_titles: If True, only import leads with target titles

        Returns:
            List of lead data dicts
        """
        leads = []
        file_path = Path(file_path)

        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return []

        try:
            # Try different encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
            content = None

            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue

            if content is None:
                logger.error(f"Could not read file with any encoding: {file_path}")
                return []

            # Parse CSV
            reader = csv.reader(content.splitlines())
            headers = next(reader)
            column_indices = self._detect_columns(headers)

            logger.info(f"Detected columns: {list(column_indices.keys())}")

            for row in reader:
                if not row:
                    continue

                lead_data = self._parse_row(row, column_indices)
                if lead_data:
                    # Apply filter
                    if filter_target_titles:
                        if lead_data.get('is_target_title'):
                            leads.append(lead_data)
                    else:
                        leads.append(lead_data)

            logger.info(f"Imported {len(leads)} leads from {file_path}")

        except Exception as e:
            logger.error(f"Error importing CSV: {e}")

        return leads

    def _parse_row(self, row: List[str], column_indices: Dict[str, int]) -> Optional[Dict[str, Any]]:
        """Parse a single row into lead data"""
        try:
            def get_value(key: str) -> Optional[str]:
                idx = column_indices.get(key)
                if idx is not None and idx < len(row):
                    return row[idx].strip() if row[idx] else None
                return None

            # Get name
            full_name = get_value('full_name')
            if not full_name:
                first = get_value('first_name') or ''
                last = get_value('last_name') or ''
                full_name = f"{first} {last}".strip()

            if not full_name:
                return None

            title = get_value('title')
            company = get_value('company')
            location = get_value('location')
            email = get_value('email')
            linkedin_url = get_value('linkedin_url')
            connection_degree = get_value('connection_degree')

            # Check if target title
            is_target = self._is_target_title(title)

            # Extract additional info
            location_info = self._extract_location_info(location)
            portfolio_info = self._estimate_portfolio_from_title(title, company)

            # Create keywords from title
            keywords = []
            if title:
                for target in self.target_titles:
                    if target.lower() in title.lower():
                        keywords.append(target)

            return {
                'name': full_name,
                'email': email,
                'platform': 'linkedin',
                'platform_username': full_name,  # LinkedIn doesn't expose usernames in exports
                'post_url': linkedin_url,
                'post_content': f"Title: {title or 'N/A'} | Company: {company or 'N/A'}",
                'post_date': datetime.utcnow(),
                'keyword_matched': ', '.join(keywords) if keywords else None,
                'title': title,
                'company': company,
                'connection_degree': connection_degree,
                'location': location_info['location'],
                'is_minnesota': location_info['is_minnesota'],
                'is_midwest': location_info['is_midwest'],
                'portfolio_size_estimate': portfolio_info['portfolio_size_estimate'],
                'units_mentioned': portfolio_info['units_mentioned'],
                'is_target_title': is_target,
                'status': 'new',
                'date_found': datetime.utcnow()
            }

        except Exception as e:
            logger.warning(f"Error parsing row: {e}")
            return None

    def import_multiple_files(self, file_paths: List[str],
                               filter_target_titles: bool = True) -> List[Dict[str, Any]]:
        """
        Import leads from multiple CSV files

        Args:
            file_paths: List of paths to CSV files
            filter_target_titles: If True, only import leads with target titles

        Returns:
            Combined list of lead data dicts
        """
        all_leads = []
        for file_path in file_paths:
            leads = self.import_csv(file_path, filter_target_titles)
            all_leads.extend(leads)

        # Remove duplicates by name (since LinkedIn URLs might differ)
        seen_names = set()
        unique_leads = []
        for lead in all_leads:
            name = lead.get('name', '').lower()
            if name and name not in seen_names:
                seen_names.add(name)
                unique_leads.append(lead)

        logger.info(f"Total unique LinkedIn leads: {len(unique_leads)}")
        return unique_leads

    def generate_search_criteria(self) -> Dict[str, Any]:
        """Generate recommended Sales Navigator search criteria"""
        return {
            'title_keywords': self.target_titles,
            'industries': [
                'Real Estate',
                'Commercial Real Estate',
                'Investment Management',
                'Property Management'
            ],
            'geography': {
                'primary': 'Minnesota, United States',
                'expanded': [
                    'Wisconsin, United States',
                    'Iowa, United States',
                    'North Dakota, United States',
                    'South Dakota, United States'
                ]
            },
            'company_headcount': '1-10',  # Small businesses
            'boolean_search': '(investor OR landlord OR "property manager" OR "real estate") AND (rental OR portfolio OR properties)',
            'notes': 'Focus on decision makers with "Owner", "Founder", "Managing" in title'
        }

    def get_demo_leads(self) -> List[Dict[str, Any]]:
        """Return demo leads for testing"""
        return [
            {
                'name': 'John Smith',
                'email': 'john.smith@example.com',
                'platform': 'linkedin',
                'platform_username': 'John Smith',
                'post_url': 'https://linkedin.com/in/john-smith-demo',
                'post_content': 'Title: Real Estate Investor & Property Manager | Company: Smith Properties LLC',
                'post_date': datetime.utcnow(),
                'keyword_matched': 'real estate, investor, property manager',
                'title': 'Real Estate Investor & Property Manager',
                'company': 'Smith Properties LLC',
                'connection_degree': '2nd',
                'location': 'Minneapolis, Minnesota',
                'is_minnesota': True,
                'is_midwest': True,
                'portfolio_size_estimate': 'medium',
                'units_mentioned': None,
                'is_target_title': True,
                'status': 'new',
                'date_found': datetime.utcnow()
            },
            {
                'name': 'Sarah Johnson',
                'email': None,
                'platform': 'linkedin',
                'platform_username': 'Sarah Johnson',
                'post_url': 'https://linkedin.com/in/sarah-johnson-demo',
                'post_content': 'Title: Landlord - 20+ Unit Portfolio | Company: Johnson Investments',
                'post_date': datetime.utcnow(),
                'keyword_matched': 'landlord, portfolio',
                'title': 'Landlord - 20+ Unit Portfolio',
                'company': 'Johnson Investments',
                'connection_degree': '3rd',
                'location': 'Milwaukee, Wisconsin',
                'is_minnesota': False,
                'is_midwest': True,
                'portfolio_size_estimate': 'large',
                'units_mentioned': 20,
                'is_target_title': True,
                'status': 'new',
                'date_found': datetime.utcnow()
            }
        ]


def main():
    """Test the LinkedIn importer"""
    importer = LinkedInImporter()

    print("LinkedIn Importer Demo\n")

    # Show search criteria recommendations
    criteria = importer.generate_search_criteria()
    print("Recommended Sales Navigator Search Criteria:")
    print(f"  Title Keywords: {', '.join(criteria['title_keywords'][:5])}...")
    print(f"  Industries: {', '.join(criteria['industries'])}")
    print(f"  Primary Geography: {criteria['geography']['primary']}")
    print(f"  Boolean Search: {criteria['boolean_search'][:60]}...")
    print()

    # Show demo leads
    leads = importer.get_demo_leads()
    print(f"Demo Leads ({len(leads)}):\n")
    for lead in leads:
        print(f"  Name: {lead['name']}")
        print(f"  Title: {lead['title']}")
        print(f"  Company: {lead['company']}")
        print(f"  Location: {lead['location']}")
        print(f"  Target Title: {lead['is_target_title']}")
        print()


if __name__ == "__main__":
    main()
