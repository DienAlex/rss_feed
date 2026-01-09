# Quick Start Guide

Get your RSS feed aggregator running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Test RSS Feeds

Before configuring anything, verify the feeds are working:

```bash
python test_feeds.py
```

This will show you which feeds are accessible and display sample articles.

## Step 3: Configure n8n Webhook

1. In n8n, create a new workflow
2. Add a Webhook node (trigger)
3. Set method to `POST`
4. Copy the webhook URL
5. Edit `config.yaml` and paste your webhook URL:

```yaml
webhook:
  url: "https://atlasarena.app.n8n.cloud/webhook/3d7659b6-0eae-4c0f-b8b4-5ac712448de8"  # Paste here
  enabled: true
```

## Step 4: Test Without Webhook

Run the aggregator and save results to a file:

```bash
python rss_aggregator.py --no-webhook --save test.json
```

Open `test.json` to see what articles were found.

## Step 5: Run with Webhook

```bash
python rss_aggregator.py
```

Check your n8n workflow to see the articles!

## Common Issues

**No articles found?**
- Increase `max_age_days` in config.yaml from 7 to 14 or 30
- Remove some keyword filters

**Webhook not working?**
- Make sure your n8n workflow is active
- Test the webhook URL with Postman or curl
- Check n8n logs

**Feed errors?**
- Some RSS feed URLs may have changed
- Disable problematic feeds: set `enabled: false`

## Next Steps

- Schedule the script to run automatically (see README.md)
- Customize the feeds list for your needs
- Build your n8n workflow to process articles
- Set up email/Slack notifications in n8n

## Need Help?

Check the full README.md for detailed documentation.
