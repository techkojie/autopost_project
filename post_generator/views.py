from django.shortcuts import render, redirect
from .models import Post, RSSFeed
from .scrapers import RSSFeedScraper, ContentAnalyzer
from django.conf import settings
from django.contrib import messages
import asyncio
from post_generator.telegram_bot import TelegramBotHandler
import logging

logger = logging.getLogger(__name__)


def dashboard(request):
    """Main dashboard view"""
    posts = Post.objects.all()[:30]
    pending_count = Post.objects.filter(status='pending').count()
    approved_count = Post.objects.filter(status='approved').count()
    rejected_count = Post.objects.filter(status='rejected').count()
    
    context = {
        'posts': posts,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
    }
    return render(request, 'dashboard.html', context)

def scrape_feeds(request):
    """Manually trigger RSS feed scraping"""
    try:
        # Initialize scraper with RSS feeds from settings
        print("🔍 Starting scrape...")
        scraper = RSSFeedScraper(settings.RSS_FEEDS)
        articles = scraper.fetch_all_feeds()
        print(f"📥 Found {len(articles)} articles")
        
        # Analyze and create posts
        analyzer = ContentAnalyzer(settings.OPENAI_API_KEY)
        created_posts = []
        skipped_posts = 0
        
        for article in articles:
            try:
                # Analyze the article
                analyzed = analyzer.analyze_article(article)
                
                # Check if post already exists (avoid duplicates)
                if not Post.objects.filter(source_url=analyzed['source_url']).exists():
                    # Create new post
                    post = Post.objects.create(**analyzed)
                    created_posts.append(post)
                    print(f"✅ Created: {post.title[:50]}")
                else:
                    skipped_posts += 1
                    print(f"⏭️ Skipped duplicate: {analyzed['title'][:50]}")
                    
            except Exception as e:
                logger.error(f"Error processing article: {str(e)}")
                print(f"❌ Error: {str(e)}")
                continue
        
        # Send new posts to Telegram
        if created_posts and settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID:
            
            
            async def send_to_telegram():
                bot_handler = TelegramBotHandler(settings.TELEGRAM_BOT_TOKEN)
                bot_handler.setup()
                
                for post in created_posts[:5]:  # Send first 5 posts only
                    try:
                        await bot_handler.send_post_for_review(settings.TELEGRAM_CHAT_ID, post)
                        print(f"📱 Sent to Telegram: {post.title[:50]}")
                    except Exception as e:
                        logger.error(f"Error sending to Telegram: {str(e)}")
            
            # Run async function
            try:
                asyncio.run(send_to_telegram())
                messages.success(
                    request,
                    f"✅ Created {len(created_posts)} posts and sent to Telegram! (Skipped {skipped_posts} duplicates)"
                )
            except Exception as e:
                messages.warning(
                    request,
                    f"✅ Created {len(created_posts)} posts but couldn't send to Telegram: {str(e)}"
                )
        elif created_posts:
            messages.success(
                request, 
                f"✅ Created {len(created_posts)} new posts! (Skipped {skipped_posts} duplicates)"
            )
        else:
            messages.warning(
                request,
                f"⚠️ No new posts created. Found {len(articles)} articles but all were duplicates."
            )
        
    except Exception as e:
        messages.error(request, f"❌ Error scraping feeds: {str(e)}")
        logger.error(f"Feed scraping error: {str(e)}")
        print(f"❌ Major error: {str(e)}")
    
    return redirect('dashboard')