from django.core.management.base import BaseCommand
from django.conf import settings
from post_generator.telegram_bot import TelegramBotHandler
import logging

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run the Telegram bot in polling mode'

    def handle(self, *args, **options):
        if not settings.TELEGRAM_BOT_TOKEN:
            self.stdout.write(
                self.style.ERROR('❌ TELEGRAM_BOT_TOKEN not configured in .env file')
            )
            return
        
        self.stdout.write(self.style.SUCCESS('🤖 Starting Telegram bot...'))
        self.stdout.write(self.style.SUCCESS(f'📡 Bot token: {settings.TELEGRAM_BOT_TOKEN[:10]}...'))
        
        bot_handler = TelegramBotHandler(settings.TELEGRAM_BOT_TOKEN)
        
        try:
            bot_handler.run_polling()
        except KeyboardInterrupt:
            self.stdout.write(self.style.SUCCESS('\n👋 Bot stopped by user'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error: {str(e)}'))