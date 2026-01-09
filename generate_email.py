#!/usr/bin/env python3
"""
HTML Email Generator for RSS Aggregator
Converts article JSON data into a beautiful HTML email using the template
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any


def load_template(template_path: str = "email_template.html") -> str:
    """Load the HTML email template"""
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: Template file '{template_path}' not found")
        sys.exit(1)


def load_articles(json_path: str) -> List[Dict[str, Any]]:
    """Load articles from JSON file"""
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: JSON file '{json_path}' not found")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in '{json_path}': {e}")
        sys.exit(1)


def format_date(date_string: str) -> str:
    """Format ISO date string to readable format"""
    try:
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime("%B %d, %Y")
    except:
        return date_string


def truncate_description(description: str, max_length: int = 200) -> str:
    """Truncate description to a maximum length"""
    if len(description) <= max_length:
        return description
    return description[:max_length].rsplit(' ', 1)[0] + '...'


def get_category_display_name(category: str) -> str:
    """Convert category code to display name"""
    category_names = {
        'skills_ai': 'AI Skills',
        'skills_development': 'Skills Development',
        'workforce_development': 'Workforce Development',
        'early_career': 'Early Career',
        'college_students': 'College Students',
        'general': 'General'
    }
    return category_names.get(category, category.replace('_', ' ').title())


def calculate_relevance_percent(score: float, max_score: float = 10.0) -> int:
    """Convert relevance score to percentage (0-100)"""
    if score <= 0:
        return 0
    return min(100, int((score / max_score) * 100))


def generate_article_html(article: Dict[str, Any]) -> str:
    """Generate HTML for a single article"""
    category = article.get('category', 'general')
    category_name = get_category_display_name(category)
    relevance_score = article.get('relevance_score', 0)
    relevance_percent = calculate_relevance_percent(relevance_score)

    html = f'''
            <div class="article">
                <div class="article-header">
                    <span class="category-badge category-{category}">{category_name}</span>
                    <span class="relevance-score">
                        Relevance
                        <span class="relevance-bar">
                            <span class="relevance-fill" style="width: {relevance_percent}%;"></span>
                        </span>
                    </span>
                </div>

                <h3 class="article-title">
                    <a href="{article.get('link', '#')}" target="_blank">{article.get('title', 'Untitled')}</a>
                </h3>

                <div class="article-meta">
                    <span>📰 {article.get('source', 'Unknown Source')}</span>
                    <span>📅 {format_date(article.get('published', ''))}</span>
                </div>

                <div class="article-description">
                    {truncate_description(article.get('description', 'No description available.'))}
                </div>

                <a href="{article.get('link', '#')}" class="read-more" target="_blank">Read Full Article →</a>
            </div>
'''
    return html


def generate_email_html(articles: List[Dict[str, Any]],
                        template_path: str = "email_template.html",
                        max_articles: int = None) -> str:
    """Generate complete HTML email from articles and template"""

    # Load template
    template = load_template(template_path)

    # Limit number of articles if specified
    if max_articles:
        articles = articles[:max_articles]

    # Calculate stats
    total_articles = len(articles)
    sources = set(article.get('source', 'Unknown') for article in articles)
    sources_count = len(sources)
    categories = set(article.get('category', 'general') for article in articles)
    categories_count = len(categories)

    # Generate articles HTML
    articles_html = '\n'.join(generate_article_html(article) for article in articles)

    # Replace placeholders
    today = datetime.now().strftime("%B %d, %Y")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Remove the example articles from template (between {{#ARTICLES}} and {{/ARTICLES}})
    # and replace with actual articles
    import re

    # Find and remove the example articles section
    template = re.sub(
        r'{{#ARTICLES}}.*?{{/ARTICLES}}',
        '',
        template,
        flags=re.DOTALL
    )

    # Replace remaining placeholders
    html = template.replace('{{DATE}}', today)
    html = html.replace('{{TOTAL_ARTICLES}}', str(total_articles))
    html = html.replace('{{SOURCES_COUNT}}', str(sources_count))
    html = html.replace('{{CATEGORIES_COUNT}}', str(categories_count))
    html = html.replace('{{TIMESTAMP}}', timestamp)

    # Insert the articles HTML before the footer
    html = html.replace('</div>\n\n        <!-- Footer -->',
                       f'{articles_html}\n        </div>\n\n        <!-- Footer -->')

    return html


def save_html(html: str, output_path: str):
    """Save HTML to file"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"✓ HTML email generated successfully: {output_path}")
    except Exception as e:
        print(f"Error: Failed to save HTML file: {e}")
        sys.exit(1)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate HTML email from RSS articles JSON')
    parser.add_argument('input', help='Input JSON file with articles (e.g., test.json)')
    parser.add_argument('-o', '--output', default='email_output.html',
                       help='Output HTML file (default: email_output.html)')
    parser.add_argument('-t', '--template', default='email_template.html',
                       help='HTML template file (default: email_template.html)')
    parser.add_argument('-m', '--max-articles', type=int,
                       help='Maximum number of articles to include')

    args = parser.parse_args()

    # Load articles
    print(f"Loading articles from {args.input}...")
    articles = load_articles(args.input)
    print(f"Found {len(articles)} articles")

    # Generate HTML
    print("Generating HTML email...")
    html = generate_email_html(articles, args.template, args.max_articles)

    # Save HTML
    save_html(html, args.output)

    # Print summary
    if args.max_articles and len(articles) > args.max_articles:
        print(f"Note: Limited output to {args.max_articles} most relevant articles")

    print(f"\nOpen {args.output} in your browser to preview the email!")


if __name__ == "__main__":
    main()
