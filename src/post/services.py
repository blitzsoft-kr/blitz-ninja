from django.db import transaction
from django.shortcuts import get_object_or_404
from ninja.errors import HttpError
from query_pager.core import PageOptions
from query_pager.django import paginate

from core.models import MediaAsset
from post.models import Post, PostImage
from post.schemas import PostCreateIn, PostUpdateIn


class PostService:
    """Service layer for post operations."""

    @staticmethod
    def list_post(options: PageOptions, query: str | None = None) -> dict:
        queryset = Post.objects.filter(is_published=True)
        if query:
            queryset = queryset.filter(title__icontains=query)
        queryset = queryset.order_by("-created_at")
        result = paginate(queryset, options)
        return {
            "total_size": result.total_size,
            "prev": result.prev,
            "next": result.next,
            "items": [PostService._to_response(p) for p in result.items],
        }

    @staticmethod
    def get_post(post_id: int) -> dict:
        post = get_object_or_404(
            Post.objects.prefetch_related("images__media_asset"),
            id=post_id,
        )
        return PostService._to_response(post)

    @staticmethod
    @transaction.atomic
    def create_post(user, payload: PostCreateIn) -> dict:
        post = Post.objects.create(
            author=user,
            title=payload.title,
            content=payload.content,
            is_published=payload.is_published,
        )

        if payload.image_ids:
            PostService._attach_images(post, payload.image_ids)

        return PostService._to_response(post)

    @staticmethod
    @transaction.atomic
    def update_post(user, post_id: int, payload: PostUpdateIn) -> dict:
        post = get_object_or_404(Post, id=post_id)

        if post.author_id != user.id:
            raise HttpError(403, "Not authorized")

        update_data = payload.dict(exclude_unset=True)
        image_ids = update_data.pop("image_ids", None)

        for field, value in update_data.items():
            setattr(post, field, value)
        post.save()

        if image_ids is not None:
            post.images.all().delete()
            PostService._attach_images(post, image_ids)

        return PostService._to_response(post)

    @staticmethod
    def delete_post(user, post_id: int) -> dict:
        post = get_object_or_404(Post, id=post_id)

        if post.author_id != user.id:
            raise HttpError(403, "Not authorized")

        post.delete()
        return {"success": True}

    @staticmethod
    def _attach_images(post: Post, image_ids: list[int]):
        assets = MediaAsset.objects.filter(id__in=image_ids)
        for order, asset in enumerate(assets):
            PostImage.objects.create(post=post, media_asset=asset, order=order)

    @staticmethod
    def _to_response(post: Post) -> dict:
        images = []
        for pi in post.images.select_related("media_asset").all():
            asset = pi.media_asset
            images.append({
                "id": asset.id,
                "url": asset.url,
            })

        return {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "images": images,
            "is_published": post.is_published,
            "created_at": post.created_at,
            "updated_at": post.updated_at,
        }
