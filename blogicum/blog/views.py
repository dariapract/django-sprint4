from django.utils import timezone
from django.core.cache import cache
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from .models import Post, Category, Comment
from .mixins import PostsEditMixin, CommentEditMixin
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from django.contrib.auth import get_user_model
from .forms import PostForm, CommentForm, ProfileForm, RegisterForm
from django.db.models import Count
from django.core.paginator import Paginator

User = get_user_model()


def get_published_posts():
    return Post.objects.filter(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True
    )


def get_paginator(request, queryset,
                  number_of_pages=10):
    paginator = Paginator(queryset, number_of_pages)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    posts = get_published_posts().select_related(
        'author', 'category', 'location'
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')
    page_obj = get_paginator(request, posts)
    context = {'page_obj': page_obj}
    return render(request, 'blog/index.html', context)


def get_post_for_user_or_404(post_id, user):
    post = get_object_or_404(
        Post.objects.select_related('author', 'category', 'location'),
        id=post_id
    )
    if user.is_authenticated and post.author_id == user.id:
        return post
    if (
        post.is_published
        and post.pub_date <= timezone.now()
        and post.category
        and post.category.is_published
    ):
        return post
    raise Http404


def post_detail(request, post_id):
    post = get_post_for_user_or_404(post_id, request.user)
    form = CommentForm()
    comments = post.comments.select_related('author').order_by('created_at')
    context = {'post': post, 'form': form, 'comments': comments}
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug,
                                 is_published=True)
    posts = (get_published_posts()
             .filter(category=category)
             .select_related('author', 'location')
             .annotate(comment_count=Count('comments'))
             .order_by('-pub_date'))
    page_obj = get_paginator(request, posts)
    context = {'category': category,
               'page_obj': page_obj}
    return render(request, 'blog/category.html', context)


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "registration/registration_form.html"
    success_url = reverse_lazy("login")


class PostUpdateView(LoginRequiredMixin, PostsEditMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "blog/create.html"
    pk_url_kwarg = "post_id"

    def dispatch(self, request, *args, **kwargs):
        post = get_object_or_404(Post, id=self.kwargs["post_id"])
        if self.request.user != post.author:
            return redirect("blog:post_detail", post_id=self.kwargs["post_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.id})


class PostCreateView(PostsEditMixin, LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class PostDeleteView(LoginRequiredMixin, PostsEditMixin, DeleteView):
    success_url = reverse_lazy("blog:index")

    def dispatch(self, request, *args, **kwargs):
        post = get_object_or_404(Post, id=kwargs["post_id"])
        if request.user != post.author:
            return redirect("blog:index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = PostForm(instance=self.object)
        return context


class UserPostListView(ListView):
    template_name = 'blog/profile.html'
    context_object_name = 'post_list'
    paginate_by = 10

    def get_queryset(self):
        self.author = get_object_or_404(User, username=self.kwargs['username'])
        qs = Post.objects.filter(author=self.author)
        if self.request.user != self.author:
            qs = qs.filter(
                pub_date__lte=timezone.now(),
                is_published=True,
                category__is_published=True,
            )
        return (
            qs
            .select_related('author', 'category', 'location')
            .annotate(comment_count=Count('comments'))
            .order_by('-pub_date')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = get_object_or_404(
            User, username=self.kwargs['username']
        )
        return context


class EditProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/detail.html'

    def form_valid(self, form):
        post = get_object_or_404(
            get_published_posts(),
            id=self.kwargs['post_id'],
        )
        form.instance.author = self.request.user
        form.instance.post = get_object_or_404(Post, id=self.kwargs['post_id'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:post_detail',
                       kwargs={'post_id': self.kwargs['post_id']})


class CommentUpdateView(LoginRequiredMixin, CommentEditMixin, UpdateView):
    form_class = CommentForm
    
    def get_success_url(self):
        return reverse(
            "blog:post_detail",
            kwargs={"post_id": self.kwargs["post_id"]},
        )


class CommentDeleteView(LoginRequiredMixin, CommentEditMixin, DeleteView):
    def get_success_url(self):
        return reverse(
            "blog:post_detail",
            kwargs={"post_id": self.kwargs["post_id"]},
        )
