from django.contrib import admin
from .models import Post, RSSFeed


@admin.register(RSSFeed)
class RSSFeedAdmin(admin.ModelAdmin):
    list_display = ['name', 'url', 'active', 'last_fetched', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['name', 'url']
    readonly_fields = ['last_fetched', 'created_at']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'source_name', 'created_at', 'approved_at']
    list_filter = ['status', 'source_name', 'created_at']
    search_fields = ['title', 'content', 'source_name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at', 'published_at', 'telegram_message_id']
    
    fieldsets = (
        ('Content', {
            'fields': ('title', 'content', 'original_content', 'analysis')
        }),
        ('Source Information', {
            'fields': ('source_url', 'source_name')
        }),
        ('Status', {
            'fields': ('status', 'telegram_message_id')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'approved_at', 'published_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_posts', 'reject_posts']
    
    def approve_posts(self, request, queryset):
        count = 0
        for post in queryset:
            post.approve()
            count += 1
        self.message_user(request, f'{count} post(s) approved successfully.')
    approve_posts.short_description = "Approve selected posts"
    
    def reject_posts(self, request, queryset):
        count = 0
        for post in queryset:
            post.reject()
            count += 1
        self.message_user(request, f'{count} post(s) rejected.')
    reject_posts.short_description = "Reject selected posts"