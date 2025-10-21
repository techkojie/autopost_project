from django.db import models
from django.utils import timezone


class RSSFeed(models.Model):
    """Model to store RSS feed sources"""
    url = models.URLField(unique=True)
    name = models.CharField(max_length=200)
    active = models.BooleanField(default=True)
    last_fetched = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "RSS Feed"
        verbose_name_plural = "RSS Feeds"


class Post(models.Model):
    """Model to store generated posts"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('edited', 'Edited'),
        ('published', 'Published'),
    ]

    title = models.CharField(max_length=500)
    content = models.TextField()
    original_content = models.TextField(blank=True)
    source_url = models.URLField()
    source_name = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending'
    )
    analysis = models.TextField(blank=True)
    telegram_message_id = models.IntegerField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Post"
        verbose_name_plural = "Posts"

    def __str__(self):
        return f"{self.title[:50]} - {self.status}"

    def approve(self):
        """Approve the post"""
        self.status = 'approved'
        self.approved_at = timezone.now()
        self.save()

    def reject(self):
        """Reject the post"""
        self.status = 'rejected'
        self.save()

    def mark_edited(self):
        """Mark post as edited"""
        self.status = 'edited'
        self.save()