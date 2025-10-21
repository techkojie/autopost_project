import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autopost.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Change these values
username = 'osejay1'
email = 'potterd219@gmail.com'
password = '0Sereme1!'  # Change this to your preferred password

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print(f'✅ Superuser "{username}" created successfully!')
else:
    print(f'⚠️ User "{username}" already exists!')