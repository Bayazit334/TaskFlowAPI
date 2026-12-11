
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Comment
from app.schemas import CommentCreate, CommentUpdate, CommentRead


router = APIRouter(
    prefix="/v1/comments",
    tags=["Comments"]
)


@router.get("/", response_model=list[CommentRead])
def get_comments(
    task_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = select(Comment).order_by(Comment.id)

    if task_id is not None:
        query = query.where(Comment.task_id == task_id)

    result = db.execute(query)
    return result.scalars().all()


@router.get("/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(Comment, comment_id)

    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")

    return comment


@router.post(
    "/",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED
)
def create_comment(data: CommentCreate, db: Session = Depends(get_db)):
    comment = Comment(**data.model_dump())

    db.add(comment)

    try:
        db.commit()
        db.refresh(comment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Task or author does not exist"
        )

    return comment


@router.patch("/{comment_id}", response_model=CommentRead)
def update_comment(
    comment_id: int,
    data: CommentUpdate,
    db: Session = Depends(get_db)
):
    comment = db.get(Comment, comment_id)

    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(comment, field, value)

    try:
        db.commit()
        db.refresh(comment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Comment data conflicts with database constraints"
        )

    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(Comment, comment_id)

    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")

    db.delete(comment)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
