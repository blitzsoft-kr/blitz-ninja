from django.db import transaction
from django.shortcuts import get_object_or_404
from ninja.errors import HttpError
from query_pager.core import PageOptions
from query_pager.django import paginate

from core.models import MediaAsset
from notice.models import Notice
from notice.schemas import NoticeCreateIn, NoticeUpdateIn


class NoticeService:
    """Service layer for notice operations."""

    @staticmethod
    def list_notice(options: PageOptions) -> dict:
        queryset = Notice.objects.filter(is_published=True).order_by("-created_at", "-id")
        result = paginate(queryset, options)
        return {
            "total_size": result.total_size,
            "prev": result.prev,
            "next": result.next,
            "items": [NoticeService._to_list_response(n) for n in result.items],
        }

    @staticmethod
    def get_notice(notice_id: int) -> dict:
        notice = get_object_or_404(
            Notice.objects.select_related("thumbnail"),
            id=notice_id,
        )
        return NoticeService._to_response(notice)

    @staticmethod
    @transaction.atomic
    def create_notice(user, payload: NoticeCreateIn) -> dict:
        thumbnail = None
        if payload.thumbnail_id:
            thumbnail = get_object_or_404(MediaAsset, id=payload.thumbnail_id)

        notice = Notice.objects.create(
            author=user,
            title=payload.title,
            thumbnail=thumbnail,
            content=payload.content,
            is_published=payload.is_published,
        )
        return NoticeService._to_response(notice)

    @staticmethod
    @transaction.atomic
    def update_notice(user, notice_id: int, payload: NoticeUpdateIn) -> dict:
        notice = get_object_or_404(Notice, id=notice_id)

        if notice.author_id != user.id:
            raise HttpError(403, "Not authorized")

        update_data = payload.dict(exclude_unset=True)
        thumbnail_id = update_data.pop("thumbnail_id", None)

        if thumbnail_id is not None:
            if thumbnail_id:
                notice.thumbnail = get_object_or_404(MediaAsset, id=thumbnail_id)
            else:
                notice.thumbnail = None

        for field, value in update_data.items():
            setattr(notice, field, value)
        notice.save()

        return NoticeService._to_response(notice)

    @staticmethod
    def delete_notice(user, notice_id: int) -> dict:
        notice = get_object_or_404(Notice, id=notice_id)

        if notice.author_id != user.id:
            raise HttpError(403, "Not authorized")

        notice.delete()
        return {"success": True}

    @staticmethod
    def _to_response(notice: Notice) -> dict:
        return {
            "id": notice.id,
            "title": notice.title,
            "thumbnail_url": notice.thumbnail_url,
            "content": notice.content,
            "is_published": notice.is_published,
            "created_at": notice.created_at,
            "updated_at": notice.updated_at,
        }

    @staticmethod
    def _to_list_response(notice: Notice) -> dict:
        return {
            "id": notice.id,
            "title": notice.title,
            "thumbnail_url": notice.thumbnail_url,
            "is_published": notice.is_published,
            "created_at": notice.created_at,
        }
