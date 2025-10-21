from post_generator.models import Post
print(f"Total posts: {Post.objects.count()}")
for post in Post.objects.all()[:5]:
    print(f"- {post.title[:50]} [{post.status}]")
exit()