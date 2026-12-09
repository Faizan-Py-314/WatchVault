from typing import Annotated

from fastapi import APIRouter, HTTPException, Form, status, Depends, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
import models
from models import RatingOption, contentCategories
from image_utils import process_profile_image, delete_profile_image
from auth import CurrentUser
from config import settings
from schemas import ContentCreate, ContentResponse, ContentUpdate

from starlette.concurrency import run_in_threadpool
from PIL import UnidentifiedImageError

router = APIRouter()

def content_create_form(
    title: Annotated[str, Form()],
    description: Annotated[str, Form()],
    categories: Annotated[contentCategories, Form()],
    rating: Annotated[RatingOption, Form()],
) -> ContentCreate:
    return ContentCreate(
        title=title,
        description=description,
        categories=categories,
        rating=rating,
    )


@router.post("", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
async def create_content(
    content: Annotated[ContentCreate, Depends(content_create_form)],
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile | None = None,
):
    filename: str | None = None

    if file and file.filename:
        file_content = await file.read()

        if len(file_content) > settings.max_upload_size_bytes:
            max_mb = settings.max_upload_size_bytes // 1024 * 1024
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size is {max_mb}MB",
            )

        try:
            filename = await run_in_threadpool(process_profile_image, file_content, 'media/posters')
        except UnidentifiedImageError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image file. Please upload a valid image (JPEG, PNG, GIF, WebP).",
            ) from err

    new_content = models.Content(
        title=content.title,
        description=content.description,
        image_file=filename,
        categories=content.categories,
        rating=content.rating,
        user_id=current_user.id,
    )

    db.add(new_content)
    db.commit()
    db.refresh(new_content)

    return new_content

@router.get('', response_model=list[ContentResponse])
def get_all_content(current_user: CurrentUser, db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Content).where(models.Content.user_id == current_user.id))
    content = result.scalars().all()

    return content

@router.get('/{content_id}', response_model=ContentResponse)
def get_content_by_id(content_id: int, current_user: CurrentUser, db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Content).where(models.Content.id == content_id))
    content = result.scalars().first()

    if not content or not content.user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Content Not Found')

    return content

@router.patch('/{content_id}', response_model=ContentResponse)
def edit_content(content_id: int, data: ContentUpdate, current_user: CurrentUser, db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Content).where(models.Content.id == content_id))
    content = result.scalars().first()

    if not content or not content.user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Content Not Found')

    updated_data = data.model_dump(exclude_unset=True)

    for field, value in updated_data.items():
        setattr(content, field, value)

    db.commit()
    db.refresh(content)

    return content

@router.patch('/{content_id}/poster', response_model=ContentResponse)
async def update_poster(content_id: int, file: UploadFile, current_user: CurrentUser, db:Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Content).where(models.Content.id == content_id))
    content = result.scalars().first()

    if not content or not content.user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Content Not Found')

    file_content = await file.read()

    if len(file_content) > settings.max_upload_size_bytes:
        max_mb = settings.max_upload_size_bytes // 1024 * 1024
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size is {max_mb}MB",
        )

    try:
        new_filename = await run_in_threadpool(process_profile_image, file_content, 'media/posters')
    except UnidentifiedImageError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image file. Please upload a valid image (JPEG, PNG, GIF, WebP).",
        ) from err

    old_filename = content.image_file

    content.image_file = new_filename
    db.commit()
    db.refresh(content)

    if old_filename:
        delete_profile_image(old_filename)

    return content

@router.delete('/{content_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_content(content_id: int, current_user:CurrentUser, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Content).where(models.Content.id == content_id))
    content = result.scalars().first()

    if not content or not content.user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Content Not Found')

    old_filename = content.image_file

    db.delete(content)
    db.commit()

    if old_filename:
        delete_profile_image(old_filename)

