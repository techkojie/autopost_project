import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from django.conf import settings
from asgiref.sync import sync_to_async

logger = logging.getLogger(__name__)


class TelegramBotHandler:
    """Handles Telegram bot interactions"""
    
    def __init__(self, token):
        self.token = token
        self.application = None

    def setup(self):
        """Initialize the bot application"""
        self.application = Application.builder().token(self.token).build()
        
        # Add command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        
        # Add button callback handler
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Add text message handler for editing
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_edit_message)
        )

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = (
            "🤖 *Welcome to Auto Post Generator Bot!*\n\n"
            "I'll send you post suggestions from RSS feeds for approval.\n\n"
            "*How it works:*\n"
            "1️⃣ You'll receive post suggestions with 3 buttons\n"
            "2️⃣ Click ✅ Approve to accept the post\n"
            "3️⃣ Click ✏️ Edit to modify the content\n"
            "4️⃣ Click ❌ Reject to decline the post\n\n"
            "Use /help for more information!"
        )
        await update.message.reply_text(welcome_message, parse_mode='Markdown')

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = (
            "📋 *Auto Post Generator Help*\n\n"
            "*Available Buttons:*\n\n"
            "✅ *Approve* - Accept and mark the post as approved\n"
            "   The post will be ready for publishing\n\n"
            "✏️ *Edit* - Modify the post content\n"
            "   After clicking, reply to my message with your new content\n\n"
            "❌ *Reject* - Decline the post\n"
            "   The post will be marked as rejected\n\n"
            "*Tips:*\n"
            "• When editing, just reply with the new text\n"
            "• You can approve the edited version after\n"
            "• Use the web dashboard for detailed management"
        )
        await update.message.reply_text(help_text, parse_mode='Markdown')

    async def send_post_for_review(self, chat_id, post):
        """Send a post to Telegram for review with action buttons"""
        try:
            # Create inline keyboard with 3 buttons
            keyboard = [
                [
                    InlineKeyboardButton("✅ Approve", callback_data=f"approve_{post.id}"),
                    InlineKeyboardButton("✏️ Edit", callback_data=f"edit_{post.id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"reject_{post.id}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Format message
            message_text = (
                f"📰 *New Post Suggestion*\n\n"
                f"*Title:*\n{post.title}\n\n"
                f"*Content:*\n{post.content}\n\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"*Source:* {post.source_name}\n"
                f"*Link:* {post.source_url}\n"
            )
            
            # Send message with buttons
            message = await self.application.bot.send_message(
                chat_id=chat_id,
                text=message_text,
                reply_markup=reply_markup,
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
            
            # Save message ID to post
            await self.save_message_id(post.id, message.message_id)
            
            logger.info(f"Sent post {post.id} to Telegram")
            return message
            
        except Exception as e:
            logger.error(f"Error sending post to Telegram: {str(e)}")
            raise

    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button clicks"""
        query = update.callback_query
        await query.answer()
        
        # Parse callback data
        action, post_id = query.data.split('_')
        post_id = int(post_id)
        
        try:
            # Import here to avoid circular imports
            from .models import Post
            post = await sync_to_async(Post.objects.get)(id=post_id)
            
            if action == 'approve':
                await self.handle_approve(query, post)
            elif action == 'edit':
                await self.handle_edit_request(query, post, context)
            elif action == 'reject':
                await self.handle_reject(query, post)
                
        except Exception as e:
            logger.error(f"Error handling button callback: {str(e)}")
            await query.message.reply_text(f"❌ Error: {str(e)}")

    async def handle_approve(self, query, post):
        """Handle post approval"""
        # Approve the post
        await sync_to_async(post.approve)()
        
        # Update message
        approved_text = (
            f"✅ *POST APPROVED*\n\n"
            f"*Title:* {post.title}\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Status: Approved ✓\n"
            f"Ready for publishing!"
        )
        
        await query.edit_message_text(
            text=approved_text,
            parse_mode='Markdown'
        )
        
        logger.info(f"Post {post.id} approved via Telegram")

    async def handle_edit_request(self, query, post, context):
        """Handle edit request - prompt user to send new content"""
        # Store post ID in user data for later
        context.user_data['editing_post_id'] = post.id
        
        edit_prompt = (
            f"✏️ *EDIT MODE ACTIVATED*\n\n"
            f"*Current content:*\n{post.content}\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"💬 Reply to this message with your edited content.\n"
            f"The post will be updated and sent back for approval."
        )
        
        await query.message.reply_text(
            text=edit_prompt,
            parse_mode='Markdown'
        )
        
        logger.info(f"Edit mode activated for post {post.id}")

    async def handle_edit_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle edited content submission"""
        # Check if user is in edit mode
        if 'editing_post_id' not in context.user_data:
            return
        
        post_id = context.user_data['editing_post_id']
        new_content = update.message.text
        
        try:
            # Import here to avoid circular imports
            from .models import Post
            post = await sync_to_async(Post.objects.get)(id=post_id)
            
            # Update post content
            post.content = new_content
            await sync_to_async(post.mark_edited)()
            
            # Create new buttons for review
            keyboard = [
                [
                    InlineKeyboardButton("✅ Approve", callback_data=f"approve_{post.id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"reject_{post.id}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send updated post for review
            updated_text = (
                f"✏️ *POST UPDATED*\n\n"
                f"*Title:* {post.title}\n\n"
                f"*New Content:*\n{new_content}\n\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"Review the updated post:"
            )
            
            await update.message.reply_text(
                text=updated_text,
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            
            # Clear edit mode
            del context.user_data['editing_post_id']
            
            logger.info(f"Post {post.id} content updated via Telegram")
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error updating post: {str(e)}")
            logger.error(f"Error updating post {post_id}: {str(e)}")

    async def handle_reject(self, query, post):
        """Handle post rejection"""
        # Reject the post
        await sync_to_async(post.reject)()
        
        # Update message
        rejected_text = (
            f"❌ *POST REJECTED*\n\n"
            f"*Title:* {post.title}\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Status: Rejected ✗\n"
            f"This post will not be published."
        )
        
        await query.edit_message_text(
            text=rejected_text,
            parse_mode='Markdown'
        )
        
        logger.info(f"Post {post.id} rejected via Telegram")

    @sync_to_async
    def save_message_id(self, post_id, message_id):
        """Save Telegram message ID to post"""
        from .models import Post
        post = Post.objects.get(id=post_id)
        post.telegram_message_id = message_id
        post.save()

    def run_polling(self):
        """Start the bot in polling mode"""
        self.setup()
        logger.info("Starting Telegram bot in polling mode...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)