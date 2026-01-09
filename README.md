# RSS Feed Aggregator for Career Development Topics

A Python-based RSS feed aggregator focused on career development, workforce trends, and skills in the age of AI. Features intelligent keyword filtering, relevance scoring, and seamless integration with n8n workflows for automated content distribution.

## Topics Covered

- Human skills / Durable skills / Soft skills / Skills in the age of AI
- Workforce development news
- Early-career jobs / Entry-level career opportunities
- Career advice for college students and job seekers

## Features

- **Multi-source aggregation**: Fetches RSS feeds from Harvard Business Review, MIT Sloan, LinkedIn, SHRM, and more
- **Smart filtering**: Keyword-based filtering with include/exclude lists and date-based filtering
- **Relevance scoring**: Automatically ranks articles by relevance based on keyword matches and recency
- **n8n integration**: Seamlessly sends articles to n8n webhooks for workflow automation
- **Flexible export**: Save articles to JSON or HTML formats for email distribution
- **Comprehensive logging**: Track feed fetching, filtering, and webhook delivery
- **Easy configuration**: YAML-based configuration for feeds, filters, and webhooks
- **Command-line interface**: Multiple options for testing, debugging, and production use

## Quick Start

Check out the [QUICKSTART.md](QUICKSTART.md) for a 5-minute setup guide!

## Installation

1. **Clone this repository**:
```bash
git clone https://github.com/yourusername/rss_feed.git
cd rss_feed
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Copy and configure the config file**:
```bash
cp config.yaml config.local.yaml
# Edit config.local.yaml with your settings
```

## Configuration

### 1. Set up your n8n webhook

Edit `config.yaml` and update the webhook URL:

```yaml
webhook:
  url: "https://your-n8n-instance.com/webhook/rss-feed"  # Replace with your actual webhook URL
  enabled: true
  batch_size: 10
```

### 2. Customize RSS feeds

The `config.yaml` file includes pre-configured feeds for:
- Harvard Business Review (AI & Skills)
- MIT Sloan Management Review
- LinkedIn Learning Blog
- SHRM Talent Acquisition
- Department of Labor
- The Muse
- Glassdoor Career Advice
- Indeed Career Guide
- NACE (National Association of Colleges and Employers)
- And more...

You can add, remove, or modify feeds in the `feeds` section:

```yaml
feeds:
  - name: "Your Feed Name"
    url: "https://example.com/feed.rss"
    category: "your_category"
    enabled: true
```

### 3. Adjust filters

Customize keyword filters and article age:

```yaml
filters:
  keywords:
    include:
      - "soft skills"
      - "entry-level"
      # Add your keywords...
    exclude:
      - "spam"
      # Add keywords to exclude...
  max_age_days: 7  # Only articles from last 7 days
```

## Usage

### Basic usage

```bash
python rss_aggregator.py
```

### Advanced options

```bash
# Use a different config file
python rss_aggregator.py --config my-config.yaml

# Save articles to JSON file (for debugging/backup)
python rss_aggregator.py --save articles.json

# Run without sending to webhook (testing mode)
python rss_aggregator.py --no-webhook

# Combine options
python rss_aggregator.py --config my-config.yaml --save output.json
```

## n8n Integration

### Webhook Payload Format

The tool sends data to your n8n webhook in the following format:

```json
{
  "articles": [
    {
      "title": "Article Title",
      "link": "https://example.com/article",
      "description": "Article description or summary",
      "published": "2025-11-19T10:00:00",
      "source": "Feed Name",
      "category": "skills_ai",
      "fetched_at": "2025-11-19T11:30:00"
    }
  ],
  "metadata": {
    "batch_number": 1,
    "total_articles": 15,
    "timestamp": "2025-11-19T11:30:00"
  }
}
```

### Setting up n8n Workflow

1. Create a new workflow in n8n
2. Add a **Webhook** node as the trigger
3. Set the webhook to accept POST requests
4. Configure response: Return `{ "status": "success" }`
5. Process the articles as needed (store in database, send notifications, etc.)
6. Copy the webhook URL and add it to `config.yaml`

### Example n8n Workflow Ideas

- **Email digest**: Aggregate articles and send a daily/weekly email summary
- **Slack notifications**: Post new articles to a Slack channel
- **Database storage**: Store articles in Airtable, PostgreSQL, or MongoDB
- **Content curation**: Filter and categorize articles for different teams
- **Analytics**: Track trending topics and popular sources

## Scheduling

### Windows (Task Scheduler)

Create a scheduled task to run the aggregator:

```powershell
# Hourly
schtasks /create /tn "RSSAggregator" /tr "python C:\path\to\rss_aggregator.py" /sc hourly

# Daily at 9 AM
schtasks /create /tn "RSSAggregator" /tr "python C:\path\to\rss_aggregator.py" /sc daily /st 09:00
```

### Linux/Mac (Cron)

Add to crontab:

```bash
# Hourly
0 * * * * cd /path/to/rss_feed && python rss_aggregator.py

# Daily at 9 AM
0 9 * * * cd /path/to/rss_feed && python rss_aggregator.py

# Every 6 hours
0 */6 * * * cd /path/to/rss_feed && python rss_aggregator.py
```

## HTML Email Export

Generate beautiful HTML emails from your aggregated articles using the included email generator:

### Quick Start

1. First, run the aggregator and save articles to JSON:
```bash
python rss_aggregator.py --no-webhook --save articles.json
```

2. Generate the HTML email:
```bash
python generate_email.py articles.json -o newsletter.html
```

3. Open `newsletter.html` in your browser to preview, or send it via email!

### Advanced Options

```bash
# Limit to top 10 articles
python generate_email.py articles.json -o newsletter.html -m 10

# Use a custom template
python generate_email.py articles.json -o newsletter.html -t my_template.html

# Use the new Atlas-style template
python generate_email.py articles.json -o newsletter.html -t "atlas-rss-newsletter (1).html"
```

**Note**: Check out `atlas-rss-newsletter-sample.html` to see a fully populated example of the newsletter with sample content.

### Email Template Features

The new template (`atlas-rss-newsletter (1).html`) features a Morning Brew-inspired design with:

- **Professional masthead** - "ALEX'S PERSONAL NEWSFEED" branding (easily customizable)
- **Responsive design** - Looks great on desktop and mobile
- **Category badges** - Color-coded by topic (AI Skills, Early Career, etc.)
- **Stats dashboard** - Quick overview of articles, sources, topics, and read time
- **Featured story section** - Highlight your top article with extended description
- **Sector spotlight** - Call out important industry trends
- **Quick bites** - Short-form news items for busy readers
- **Clean typography** - Uses Source Serif 4 for headlines and Inter for body text
- **Easy customization** - Edit the template to match your branding

### Newsletter Preview

The generated newsletter includes several key sections. Here's what it looks like with real content:

#### Header & Stats
```
ALEX'S PERSONAL NEWSFEED
Career Intelligence Digest

Wednesday, January 8, 2026

This Week's Numbers
Articles: 12  |  Sources: 8  |  Topics: 5  |  Read Time: 18m
```

#### Featured Story Example
```
ARTIFICIAL INTELLIGENCE

OpenAI Unveils GPT-5, Promising Major Leap in Reasoning Capabilities

OpenAI announced GPT-5 this morning, claiming it represents the biggest jump in AI
reasoning since GPT-4's debut. The model can now solve complex multi-step problems
without explicit prompting and demonstrated near-human performance on graduate-level
exams. CEO Sam Altman called it "the first model that can truly think through problems
like a human expert."

TechCrunch · Jan 8, 2026 · 5 min read
```

#### Article List Example
```
REMOTE WORK

Meta Backtracks on Office Return Policy After Talent Exodus

Three months after mandating a full five-day return to office, Meta quietly reversed
course yesterday. Internal documents show the company lost 18% of its senior engineers
to competitors offering remote flexibility. The new policy allows three remote days
per week.

Bloomberg · Jan 7, 2026

---

CAREER DEVELOPMENT

The New Premium Skill: AI Prompt Engineering Salaries Hit $250K

Anthropic and OpenAI are now offering quarter-million dollar packages for prompt
engineers—professionals who craft optimal AI instructions. The role didn't exist two
years ago. Now it's among tech's hottest jobs, requiring linguistics knowledge,
technical savvy, and creative problem-solving.

Wall Street Journal · Jan 6, 2026
```

#### Sector Spotlight Example
```
SECTOR SPOTLIGHT

Climate Tech — Investment in climate technology doubled to $87B in 2025, driven by
breakthrough battery tech and carbon capture innovations. Clean energy jobs now
outnumber fossil fuel positions 3:1 in the US. Major players like Stripe and Shopify
are aggressively recruiting engineers with sustainability expertise.
```

#### Quick Bites Example
```
QUICK BITES

→ Google announces Project Starlight, an AI that writes production-ready code (Verge)
→ LinkedIn launches "Skill Certificates" to verify professional expertise (LinkedIn)
→ Tech layoffs drop 60% year-over-year as hiring rebounds (Layoffs.fyi)
→ Developer survey: 78% now use AI coding assistants daily (Stack Overflow)
```

A complete sample newsletter with filled-in content is available in `atlas-rss-newsletter-sample.html` for reference.

### Using with n8n

You can integrate the HTML email generation into your n8n workflow:

1. Run the aggregator with `--save` to create JSON output
2. Use n8n's Execute Command node to run `generate_email.py`
3. Use n8n's Email node to send the generated HTML
4. Schedule this workflow to send daily/weekly digests

## Logging

Logs are written to `rss_aggregator.log` by default. Configure logging in `config.yaml`:

```yaml
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  file: "rss_aggregator.log"
```

## Testing

Before running in production:

1. Test without webhook:
```bash
python rss_aggregator.py --no-webhook --save test.json
```

2. Review the saved articles in `test.json`

3. Verify your n8n webhook is working with a small test

4. Run with webhook enabled:
```bash
python rss_aggregator.py
```

## Troubleshooting

### No articles found
- Check if the RSS feed URLs are still valid
- Adjust the `max_age_days` filter (may be too restrictive)
- Review keyword filters - try removing some include keywords

### Webhook errors
- Verify your n8n webhook URL is correct and accessible
- Check n8n workflow is active
- Review n8n logs for errors
- Test webhook with a tool like Postman

### Feed parsing errors
- Some feeds may be malformed or unavailable
- Check the logs for specific error messages
- Disable problematic feeds in `config.yaml`

## Customization

### Adding new feeds

Research RSS feeds for your topics using:
- RSS feed directories
- News sites' RSS pages (usually `/feed`, `/rss`, or `/feed.xml`)
- Blog platforms (WordPress, Medium, etc. typically have RSS)

### Categories

Organize feeds with custom categories:
- `skills_ai` - AI and future skills
- `skills_development` - General skill development
- `workforce_development` - Workforce trends
- `early_career` - Entry-level and early career
- `college_students` - College student career advice

Use these categories in n8n to route content appropriately.

## Project Structure

```
rss_feed/
├── rss_aggregator.py                  # Main RSS aggregator application
├── generate_email.py                  # HTML email generator script
├── test_feeds.py                      # Feed testing utility
├── config.yaml                        # Main configuration file
├── config.example.yaml                # Example configuration template
├── atlas-rss-newsletter (1).html     # HTML email template (with placeholders)
├── atlas-rss-newsletter-sample.html  # Sample newsletter with filled content
├── email_template.html                # Legacy HTML email template
├── requirements.txt                   # Python dependencies
├── .gitignore                        # Git ignore patterns
├── README.md                         # Main documentation
├── QUICKSTART.md                     # Quick start guide
└── rss_aggregator.log                # Log file (generated)
```

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes and test thoroughly
4. Update documentation as needed
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Ideas for Contributions

- Add more RSS feed sources
- Implement new filtering strategies
- Create additional export formats (Markdown, CSV, etc.)
- Add support for other automation platforms (Zapier, Make, etc.)
- Improve the relevance scoring algorithm
- Add unit tests

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

- **Issues**: Report bugs or request features via [GitHub Issues](https://github.com/yourusername/rss_feed/issues)
- **Discussions**: Ask questions or share ideas in [GitHub Discussions](https://github.com/yourusername/rss_feed/discussions)

## Acknowledgments

This tool aggregates content from various RSS feeds for educational and career development purposes. Please respect the terms of service and copyright of the original content sources.
