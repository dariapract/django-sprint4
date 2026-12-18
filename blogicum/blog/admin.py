# ice_cream/admin.py
from django.contrib import admin

from .models import Category
from .models import Location
from .models import Post
from .models import Comment

@admin.action(description='Скрыть выбранные публикации')
def hide_posts(modeladmin, request, queryset):
    queryset.update(is_published=False)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'text',          
        'pub_date',
        'author',
        'category',
        'location',
        'is_published',
    )
    list_editable = ('is_published',)
    list_filter = ('category', 'is_published')
    search_fields = ('author', 'title', 'text', 'is_published')
    list_display_links = ('id', 'title')
    actions = (hide_posts,)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'slug', 'is_published')


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_published')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'post', 'author', 'created_at')
