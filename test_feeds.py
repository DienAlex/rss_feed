#!/usr/bin/env python3
"""
Quick test script to verify RSS feeds are accessible
Run this before configuring your n8n webhook
"""

import feedparser
import yaml
from datetime import datetime


def test_feed(feed_config):
    """Test a single feed"""
    name = feed_config.get('name', 'Unknown')
    url = feed_config.get('url')

    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"URL: {url}")
    print(f"{'='*60}")

    try:
        feed = feedparser.parse(url)

        if feed.bozo:
            print(f"⚠️  Warning: Feed may have issues")

        if not feed.entries:
            print(f"❌ No entries found")
            return False

        print(f"✓ Found {len(feed.entries)} entries")

        # Show first 3 entries
        print("\nRecent articles:")
        for i, entry in enumerate(feed.entries[:3], 1):
            title = entry.get('title', 'No title')
            published = entry.get('published', entry.get('updated', 'No date'))
            print(f"\n  {i}. {title}")
            print(f"     Published: {published}")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Test all configured feeds"""
    print("RSS Feed Tester")
    print("="*60)

    # Load config
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print("❌ config.yaml not found")
        return

    feeds = config.get('feeds', [])
    enabled_feeds = [f for f in feeds if f.get('enabled', True)]

    print(f"\nTesting {len(enabled_feeds)} enabled feeds...\n")

    results = []
    for feed_config in enabled_feeds:
        success = test_feed(feed_config)
        results.append((feed_config.get('name'), success))

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")

    success_count = sum(1 for _, success in results if success)
    total_count = len(results)

    print(f"\n✓ Successful: {success_count}/{total_count}")

    if success_count < total_count:
        print("\nFailed feeds:")
        for name, success in results:
            if not success:
                print(f"  ❌ {name}")

    print("\nNext steps:")
    print("1. Fix any failed feeds (update URLs or disable them)")
    print("2. Configure your n8n webhook URL in config.yaml")
    print("3. Run: python rss_aggregator.py --no-webhook --save test.json")
    print("4. Review test.json to see what articles will be sent")
    print("5. Run: python rss_aggregator.py (with webhook enabled)")


if __name__ == "__main__":
    main()
