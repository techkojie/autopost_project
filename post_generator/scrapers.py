import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class RSSFeedScraper:
    """Scrapes articles from RSS feeds"""
    
    def __init__(self, feed_urls):
        self.feed_urls = feed_urls

    def fetch_all_feeds(self):
        """Fetch articles from all RSS feeds"""
        all_articles = []
        
        for feed_url in self.feed_urls:
            try:
                articles = self.fetch_feed(feed_url)
                all_articles.extend(articles)
                logger.info(f"Fetched {len(articles)} articles from {feed_url}")
            except Exception as e:
                logger.error(f"Error fetching {feed_url}: {str(e)}")
                continue
        
        return all_articles

    def fetch_feed(self, feed_url):
        """Fetch articles from a single RSS feed"""
        articles = []
        
        try:
            # Parse the RSS feed
            feed = feedparser.parse(feed_url)
            
            # Get feed title
            feed_title = feed.feed.get('title', feed_url)
            
            # Loop through entries (articles)
            for entry in feed.entries[:10]:  # Limit to 10 articles per feed
                article = {
                    'title': entry.get('title', 'No Title'),
                    'link': entry.get('link', ''),
                    'summary': entry.get('summary', ''),
                    'published': entry.get('published', ''),
                    'source': feed_title,
                }
                
                # Try to get full content if available
                if hasattr(entry, 'content'):
                    article['content'] = entry.content[0].value
                else:
                    article['content'] = article['summary']
                
                articles.append(article)
                
        except Exception as e:
            logger.error(f"Error parsing feed {feed_url}: {str(e)}")
            raise
        
        return articles

    def clean_html(self, html_content):
        """Remove HTML tags from content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text(separator=' ', strip=True)


class ContentAnalyzer:
    """Analyzes article content and generates social media posts"""
    
    def __init__(self, openai_api_key=None):
        self.openai_api_key = openai_api_key

    def analyze_article(self, article):
        """Analyze article and generate post content"""
        title = article['title']
        content = self.clean_content(article.get('content', article.get('summary', '')))
        
        # Basic analysis (we'll enhance this later with AI)
        analysis = {
            'engagement_score': self.calculate_engagement_score(title, content),
            'keywords': self.extract_keywords(content),
            'sentiment': 'neutral',
            'recommended': True
        }
        
        # Generate social media post content
        post_content = self.generate_post_content(title, content, analysis)
        
        return {
            'title': title,
            'content': post_content,
            'original_content': content,
            'analysis': str(analysis),
            'source_url': article['link'],
            'source_name': article['source']
        }

    def clean_content(self, html_content):
        """Remove HTML and clean content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)
        return text[:1000]  # Limit to 1000 characters

    def calculate_engagement_score(self, title, content):
        """Calculate basic engagement score (0-10)"""
        score = 0
        
        # Title length score
        if 40 <= len(title) <= 70:
            score += 3
        
        # Content length score
        if len(content) > 200:
            score += 2
        
        # Keyword presence in title
        engaging_words = ['breaking', 'new', 'exclusive', 'revealed', 'update', 'urgent']
        for word in engaging_words:
            if word.lower() in title.lower():
                score += 1
        
        return min(score, 10)

    def extract_keywords(self, content):
        """Extract basic keywords from content"""
        # Simple word frequency extraction
        words = content.lower().split()
        word_freq = {}
        
        # Common words to ignore
        stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by', 'from', 'that', 'this'}
        
        for word in words:
            # Clean word
            word = word.strip('.,!?;:"()[]{}')
            if len(word) > 4 and word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        # Return top 5 keywords
        return [word for word, freq in sorted_words[:5]]

    def generate_post_content(self, title, content, analysis):
        """Generate social media post content"""
        # Create a concise post from the article
        summary = content[:280] + "..." if len(content) > 280 else content
        
        # Build the post
        post = f"📰 {title}\n\n{summary}\n\n"
        
        # Add hashtags from keywords
        if analysis['keywords']:
            hashtags = ' '.join([f"#{kw.replace(' ', '').capitalize()}" for kw in analysis['keywords'][:3]])
            post += f"{hashtags}"
        
        return post