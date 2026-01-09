#!/usr/bin/env python3
"""
RSS Feed Aggregator for Career Development Topics
Fetches RSS feeds and sends updates to n8n webhook
"""

import feedparser
import requests
import yaml
import logging
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import json
import sys
from typing import List, Dict, Any
import time


class RSSAggregator:
    """RSS Feed Aggregator with n8n webhook integration"""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the aggregator with configuration"""
        self.config = self._load_config(config_path)
        self._setup_logging()
        self.articles = []

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logging.error(f"Configuration file not found: {config_path}")
            sys.exit(1)
        except yaml.YAMLError as e:
            logging.error(f"Error parsing configuration file: {e}")
            sys.exit(1)

    def _setup_logging(self):
        """Set up logging configuration"""
        log_level = self.config.get('logging', {}).get('level', 'INFO')
        log_file = self.config.get('logging', {}).get('file', 'rss_aggregator.log')

        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _parse_date(self, date_string: str) -> datetime:
        """Parse date string to datetime object"""
        try:
            return date_parser.parse(date_string)
        except Exception as e:
            self.logger.warning(f"Error parsing date '{date_string}': {e}")
            return datetime.now()

    def _is_recent(self, article_date: datetime) -> bool:
        """Check if article is within the configured max age"""
        max_age_days = self.config.get('filters', {}).get('max_age_days', 7)
        # Make cutoff_date timezone-aware if article_date is timezone-aware
        cutoff_date = datetime.now()
        if article_date.tzinfo is not None:
            from datetime import timezone
            cutoff_date = datetime.now(timezone.utc)
        cutoff_date = cutoff_date - timedelta(days=max_age_days)
        return article_date > cutoff_date

    def _matches_keywords(self, text: str) -> bool:
        """Check if text matches include/exclude keyword filters"""
        if not text:
            return False

        text_lower = text.lower()
        filters = self.config.get('filters', {})

        # Check exclude keywords first
        exclude_keywords = filters.get('keywords', {}).get('exclude', [])
        for keyword in exclude_keywords:
            if keyword.lower() in text_lower:
                return False

        # Check include keywords
        include_keywords = filters.get('keywords', {}).get('include', [])
        if not include_keywords:
            return True

        for keyword in include_keywords:
            if keyword.lower() in text_lower:
                return True

        return False

    def _calculate_relevance_score(self, article: Dict[str, Any]) -> float:
        """Calculate relevance score for an article based on keyword matches and recency"""
        score = 0.0
        filters = self.config.get('filters', {})
        include_keywords = filters.get('keywords', {}).get('include', [])

        title = article.get('title', '').lower()
        description = article.get('description', '').lower()

        # Score based on keyword matches
        for keyword in include_keywords:
            keyword_lower = keyword.lower()
            # Title matches are worth more (3 points)
            if keyword_lower in title:
                score += 3.0
            # Description matches are worth less (1 point)
            elif keyword_lower in description:
                score += 1.0

        # Recency bonus - newer articles get higher scores
        try:
            article_date = date_parser.parse(article['published'])
            days_old = (datetime.now() - article_date).days
            max_age_days = self.config.get('filters', {}).get('max_age_days', 21)
            # Normalize recency score (0-2 points, newer = higher)
            recency_score = 2.0 * (1 - (days_old / max_age_days))
            score += max(0, recency_score)
        except:
            pass

        return score

    def fetch_feed(self, feed_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fetch and parse a single RSS feed"""
        feed_name = feed_config.get('name', 'Unknown')
        feed_url = feed_config.get('url')
        category = feed_config.get('category', 'general')

        self.logger.info(f"Fetching feed: {feed_name}")

        try:
            feed = feedparser.parse(feed_url)
            articles = []

            for entry in feed.entries:
                # Extract article data
                title = entry.get('title', 'No title')
                link = entry.get('link', '')
                description = entry.get('description', entry.get('summary', ''))
                published = entry.get('published', entry.get('updated', ''))

                # Parse date
                if published:
                    article_date = self._parse_date(published)
                else:
                    article_date = datetime.now()

                # Apply filters
                if not self._is_recent(article_date):
                    continue

                # Check keywords in title and description
                search_text = f"{title} {description}"
                if not self._matches_keywords(search_text):
                    continue

                # Create article object
                article = {
                    'title': title,
                    'link': link,
                    'description': description,
                    'published': article_date.isoformat(),
                    'source': feed_name,
                    'category': category,
                    'fetched_at': datetime.now().isoformat()
                }

                articles.append(article)

            self.logger.info(f"Found {len(articles)} relevant articles from {feed_name}")
            return articles

        except Exception as e:
            self.logger.error(f"Error fetching feed '{feed_name}': {e}")
            return []

    def fetch_all_feeds(self) -> List[Dict[str, Any]]:
        """Fetch all enabled RSS feeds"""
        all_articles = []
        feeds = self.config.get('feeds', [])

        for feed_config in feeds:
            if not feed_config.get('enabled', True):
                continue

            articles = self.fetch_feed(feed_config)
            all_articles.extend(articles)

            # Be nice to servers - small delay between requests
            time.sleep(1)

        # Calculate relevance scores and sort by relevance
        for article in all_articles:
            article['relevance_score'] = self._calculate_relevance_score(article)

        # Sort by relevance score (highest first)
        all_articles.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        self.logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles

    def send_to_webhook(self, articles: List[Dict[str, Any]]) -> bool:
        """Send articles to n8n webhook"""
        webhook_config = self.config.get('webhook', {})

        if not webhook_config.get('enabled', True):
            self.logger.info("Webhook is disabled, skipping send")
            return False

        webhook_url = webhook_config.get('url')
        if not webhook_url or 'your-n8n-instance' in webhook_url:
            self.logger.warning("Webhook URL not configured properly")
            return False

        batch_size = webhook_config.get('batch_size', 10)

        # Send articles in batches
        for i in range(0, len(articles), batch_size):
            batch = articles[i:i + batch_size]

            payload = {
                'articles': batch,
                'metadata': {
                    'batch_number': i // batch_size + 1,
                    'total_articles': len(articles),
                    'timestamp': datetime.now().isoformat()
                }
            }

            try:
                response = requests.post(
                    webhook_url,
                    json=payload,
                    headers={'Content-Type': 'application/json'},
                    timeout=30
                )

                response.raise_for_status()
                self.logger.info(f"Successfully sent batch {i // batch_size + 1} to webhook")

            except requests.exceptions.RequestException as e:
                self.logger.error(f"Error sending to webhook: {e}")
                return False

        return True

    def run(self):
        """Main execution method"""
        self.logger.info("Starting RSS aggregator")

        # Fetch all feeds
        articles = self.fetch_all_feeds()

        if not articles:
            self.logger.info("No articles found matching criteria")
            return

        # Send to webhook
        success = self.send_to_webhook(articles)

        if success:
            self.logger.info("RSS aggregation completed successfully")
        else:
            self.logger.warning("RSS aggregation completed with warnings")

        return articles

    def save_to_file(self, articles: List[Dict[str, Any]], filename: str = "articles.json"):
        """Save articles to JSON file (optional, for debugging/backup)"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(articles, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Articles saved to {filename}")
        except Exception as e:
            self.logger.error(f"Error saving articles to file: {e}")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='RSS Feed Aggregator for Career Development Topics')
    parser.add_argument('--config', default='config.yaml', help='Path to configuration file')
    parser.add_argument('--save', help='Save articles to JSON file')
    parser.add_argument('--no-webhook', action='store_true', help='Disable webhook sending')

    args = parser.parse_args()

    # Create aggregator
    aggregator = RSSAggregator(args.config)

    # Disable webhook if requested
    if args.no_webhook:
        aggregator.config['webhook']['enabled'] = False

    # Run aggregation
    articles = aggregator.run()

    # Save to file if requested
    if args.save and articles:
        aggregator.save_to_file(articles, args.save)

    print(f"\nProcessed {len(articles) if articles else 0} articles")


if __name__ == "__main__":
    main()
