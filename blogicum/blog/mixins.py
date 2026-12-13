from django.shortcuts import get_object_or_404, redirect

from .models import Comment, Post


class PostsQuerySetMixin:
    def get_queryset(self):
        return Post.objects.all()


class PostsEditMixin:
    model = Post
    pk_url_kwarg = "post_id"
    template_name = "blog/create.html"
    queryset = Post.objects.select_related("author", "location", "category")


class CommentEditMixin:
    model = Comment
    pk_url_kwarg = "comment_id"
    context_object_name = "comment"
    template_name = "blog/comment.html"

    def get_queryset(self):
        return Comment.objects.filter(post_id=self.kwargs["post_id"])

    def dispatch(self, request, *args, **kwargs):
        comment = get_object_or_404(
            Comment,
            id=kwargs["comment_id"],
            post_id=kwargs["post_id"],
        )
        if comment.author != request.user:
            return redirect(
                "blog:post_detail",
                post_id=kwargs["post_id"],
            )
        return super().dispatch(request, *args, **kwargs)
