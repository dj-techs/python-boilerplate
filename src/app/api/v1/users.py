"""User CRUD endpoints. Reference example for new domain modules."""

from __future__ import annotations

from fastapi import APIRouter, Query, Response, status

from app.api.deps import UserServiceDep
from app.domain.users.models import (
    CreateUserRequest,
    UpdateUserRequest,
    UserResponse,
)

router = APIRouter()


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse,
    summary="Create a user",
)
async def create_user(payload: CreateUserRequest, service: UserServiceDep) -> UserResponse:
    user = await service.create(
        email=payload.email,
        name=payload.name,
        password=payload.password,
    )
    return UserResponse.model_validate(user)


@router.get(
    "",
    response_model=list[UserResponse],
    summary="List users (cursor pagination)",
)
async def list_users(
    service: UserServiceDep,
    limit: int = Query(50, ge=1, le=200),
    after_id: int | None = Query(None, ge=0),
) -> list[UserResponse]:
    users = await service.list(limit=limit, after_id=after_id)
    return [UserResponse.model_validate(u) for u in users]


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID",
)
async def get_user(user_id: int, service: UserServiceDep) -> UserResponse:
    user = await service.get(user_id)
    return UserResponse.model_validate(user)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user",
)
async def update_user(
    user_id: int, payload: UpdateUserRequest, service: UserServiceDep
) -> UserResponse:
    user = await service.update(
        user_id, name=payload.name, is_active=payload.is_active
    )
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete a user",
)
async def delete_user(user_id: int, service: UserServiceDep) -> Response:
    await service.delete(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
