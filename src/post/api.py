from ninja import Query, Router
from ninja_jwt.authentication import JWTAuth
from query_pager.core import PageOptions

from post.schemas import PostCreateIn, PostOut, PostUpdateIn
from post.services import PostService

router = Router(tags=["post"])


@router.get("/", response=dict)
def list_post(
    request,
    cursor: str | None = Query(None),
    size: int = Query(20, ge=1, le=100),
    query: str | None = Query(None),
):
    """List all published posts (cursor-paginated, filterable by title)."""
    options = PageOptions(cursor=cursor, size=size)
    return PostService.list_post(options, query=query)


@router.post("/", response=PostOut, auth=JWTAuth())
def create_post(request, payload: PostCreateIn):
    """Create a new post."""
    return PostService.create_post(request.user, payload)


@router.get("/{post_id}/", response=PostOut)
def get_post(request, post_id: int):
    """Get post by ID."""
    return PostService.get_post(post_id)


@router.patch("/{post_id}/", response=PostOut, auth=JWTAuth())
def update_post(request, post_id: int, payload: PostUpdateIn):
    """Update post (owner only)."""
    return PostService.update_post(request.user, post_id, payload)


@router.delete("/{post_id}/", auth=JWTAuth())
def delete_post(request, post_id: int):
    """Delete post (owner only)."""
    return PostService.delete_post(request.user, post_id)
