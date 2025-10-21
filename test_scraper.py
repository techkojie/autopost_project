import os
import sys
import django

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set Django settings module BEFORE importing anything Django-related
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autopost.settings')

# Setup Django
django.setup()

# NOW we can import Django models and settings
from post_generator.scrapers import RSSFeedScraper, ContentAnalyzer
from django.conf import settings

# Test scraping
print("=" * 60)
print("🔍 Testing RSS Scraper")
print("=" * 60)

try:
    scraper = RSSFeedScraper(settings.RSS_FEEDS[:2])  # Test with first 2 feeds
    articles = scraper.fetch_all_feeds()

    print(f"\n✅ Successfully fetched {len(articles)} articles\n")

    if articles:
        # Show first 3 articles
        for i, article in enumerate(articles[:3], 1):
            print(f"📰 Article {i}:")
            print(f"   Title: {article['title'][:60]}...")
            print(f"   Source: {article['source']}")
            print(f"   Link: {article['link'][:50]}...")
            print(f"   Summary: {article['summary'][:80]}...\n")
        
        # Test analyzer on first article
        print("=" * 60)
        print("🤖 Testing Content Analyzer")
        print("=" * 60)
        
        analyzer = ContentAnalyzer()
        analyzed = analyzer.analyze_article(articles[0])
        
        print(f"\n✅ Generated Post Content:\n")
        print(analyzed['content'])
        print(f"\n📊 Engagement Score: {eval(analyzed['analysis']).get('engagement_score', 'N/A')}")
        print(f"🔑 Keywords: {', '.join(eval(analyzed['analysis']).get('keywords', []))}")
        
    else:
        print("⚠️ No articles found. Check your internet connection or RSS feed URLs.")

except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ Test Complete!")
print("=" * 60)