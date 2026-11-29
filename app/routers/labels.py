
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Label
from app.schemas import LabelCreate, LabelUpdate, LabelRead


router = APIRouter(
    prefix="/v1/labels",
    tags=["Labels"]
)


@router.get("/", response_model=list[LabelRead])
def get_labels(db: Session = Depends(get_db)):
    result = db.execute(select(Label).order_by(Label.id))
    return result.scalars().all()


@router.get("/{label_id}", response_model=LabelRead)
def get_label(label_id: int, db: Session = Depends(get_db)):
    label = db.get(Label, label_id)

    if label is None:
        raise HTTPException(status_code=404, detail="Label not found")

    return label


@router.post(
    "/",
    response_model=LabelRead,
    status_code=status.HTTP_201_CREATED
)
def create_label(data: LabelCreate, db: Session = Depends(get_db)):
    label = Label(**data.model_dump())

    db.add(label)

    try:
        db.commit()
        db.refresh(label)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Label with this name already exists"
        )

    return label


@router.patch("/{label_id}", response_model=LabelRead)
def update_label(
    label_id: int,
    data: LabelUpdate,
    db: Session = Depends(get_db)
):
    label = db.get(Label, label_id)

    if label is None:
        raise HTTPException(status_code=404, detail="Label not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(label, field, value)

    try:
        db.commit()
        db.refresh(label)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Label name already exists or data conflicts"
        )

    return label


@router.delete("/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_label(label_id: int, db: Session = Depends(get_db)):
    label = db.get(Label, label_id)

    if label is None:
        raise HTTPException(status_code=404, detail="Label not found")

    db.delete(label)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Label cannot be deleted")

    return Response(status_code=status.HTTP_204_NO_CONTENT)
