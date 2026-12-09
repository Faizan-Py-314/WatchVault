from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status
from PIL import UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from auth import CurrentUser
from config import settings
from database import get_db
from image_utils import delete_profile_image, process_profile_image
import models
from models import protagonistRoles
from schemas import CharacterCreate, CharacterResponse, CharacterUpdate

router = APIRouter()
BYTES_PER_MB = 1024 * 1024


def character_create_form(
    name: Annotated[str, Form()],
    description: Annotated[str, Form()],
    protagonist: Annotated[protagonistRoles, Form()],
) -> CharacterCreate:
    return CharacterCreate(
        name=name,
        description=description,
        protagonist=protagonist,
    )


def _get_owned_content(content_id: int, current_user: CurrentUser, db: Session,) -> models.Content:
    content = db.execute(select(models.Content).where(models.Content.id == content_id)).scalars().first()

    if not content or content.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content Not Found",
        )

    return content


def _get_owned_character(content_id: int, character_id: int, current_user: CurrentUser, db: Session) -> models.Characters:
    _get_owned_content(content_id, current_user, db)

    character = db.execute(
        select(models.Characters).where(
            models.Characters.id == character_id,
            models.Characters.content_id == content_id,
        )
    ).scalars().first()

    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character Not Found",
        )

    return character


@router.post("", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
async def create_character(
    content_id: int,
    character: Annotated[CharacterCreate, Depends(character_create_form)],
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile | None = None,
):
    _get_owned_content(content_id, current_user, db)

    filename: str | None = None

    if file and file.filename:
        file_content = await file.read()

        if len(file_content) > settings.max_upload_size_bytes:
            max_mb = settings.max_upload_size_bytes // BYTES_PER_MB
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size is {max_mb}MB",
            )

        try:
            filename = await run_in_threadpool(
                process_profile_image,
                file_content,
                "media/characters",
            )
        except UnidentifiedImageError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image file. Please upload a valid image (JPEG, PNG, GIF, WebP).",
            ) from err

    new_character = models.Characters(
        name=character.name,
        description=character.description,
        image_file=filename,
        protagonist=character.protagonist,
        content_id=content_id,
    )

    db.add(new_character)
    db.commit()
    db.refresh(new_character)

    return new_character


@router.get("", response_model=list[CharacterResponse])
def get_all_characters(
    content_id: int,
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    _get_owned_content(content_id, current_user, db)

    characters = db.execute(
        select(models.Characters).where(models.Characters.content_id == content_id)
    ).scalars().all()

    return characters


@router.get("/{character_id}", response_model=CharacterResponse)
def get_character_by_id(
    content_id: int,
    character_id: int,
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    return _get_owned_character(content_id, character_id, current_user, db)


@router.patch("/{character_id}", response_model=CharacterResponse)
def edit_character(
    content_id: int,
    character_id: int,
    data: CharacterUpdate,
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    character = _get_owned_character(content_id, character_id, current_user, db)

    updated_data = data.model_dump(exclude_unset=True)
    for field, value in updated_data.items():
        setattr(character, field, value)

    db.commit()
    db.refresh(character)

    return character


@router.patch("/{character_id}/picture", response_model=CharacterResponse)
async def update_character_picture(
    content_id: int,
    character_id: int,
    file: UploadFile,
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    character = _get_owned_character(content_id, character_id, current_user, db)

    file_content = await file.read()

    if len(file_content) > settings.max_upload_size_bytes:
        max_mb = settings.max_upload_size_bytes // BYTES_PER_MB
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size is {max_mb}MB",
        )

    try:
        new_filename = await run_in_threadpool(
            process_profile_image,
            file_content,
            "media/characters",
        )
    except UnidentifiedImageError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image file. Please upload a valid image (JPEG, PNG, GIF, WebP).",
        ) from err

    old_filename = character.image_file

    character.image_file = new_filename
    db.commit()
    db.refresh(character)

    if old_filename:
        delete_profile_image(old_filename)

    return character


@router.delete("/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_character(
    content_id: int,
    character_id: int,
    current_user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    character = _get_owned_character(content_id, character_id, current_user, db)

    old_filename = character.image_file

    db.delete(character)
    db.commit()

    if old_filename:
        delete_profile_image(old_filename)