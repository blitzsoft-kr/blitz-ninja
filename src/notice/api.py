from ninja import Query, Router
from ninja_jwt.authentication import JWTAuth
from query_pager.core import PageOptions

from notice.schemas import NoticeCreateIn, NoticeOut, NoticeUpdateIn
from notice.services import NoticeService

router = Router(tags=["notice"])


@router.get("/", response=dict)
def list_notice(
    request,
    cursor: str | None = Query(None),
    size: int = Query(20, ge=1, le=100),
):
    """List all published notices (cursor-paginated)."""
    options = PageOptions(cursor=cursor, size=size)
    return NoticeService.list_notice(options)


@router.post("/", response=NoticeOut, auth=JWTAuth())
def create_notice(request, payload: NoticeCreateIn):
    """Create a new notice."""
    return NoticeService.create_notice(request.user, payload)


@router.get("/{notice_id}/", response=NoticeOut)
def get_notice(request, notice_id: int):
    """Get notice by ID."""
    return NoticeService.get_notice(notice_id)


@router.patch("/{notice_id}/", response=NoticeOut, auth=JWTAuth())
def update_notice(request, notice_id: int, payload: NoticeUpdateIn):
    """Update notice (author only)."""
    return NoticeService.update_notice(request.user, notice_id, payload)


@router.delete("/{notice_id}/", auth=JWTAuth())
def delete_notice(request, notice_id: int):
    """Delete notice (author only)."""
    return NoticeService.delete_notice(request.user, notice_id)
