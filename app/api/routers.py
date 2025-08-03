"""Endpoints module."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from dependency_injector.wiring import Provide, inject
from requests import get

from app.api_dep import get_user_service

from app.depends_containers import DependsContainer
from app.repositories import NotFoundError
from app.services import UserService

router = APIRouter()


@router.get("/users/list")
# @inject
async def get_list(
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.get_users()


# @router.get("/users/{user_id}")
# # @inject
# async def get_by_id(
#     user_id: int,
#     user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
# ):
#     try:
#         return await user_service.get_user_by_id(user_id)
#     except NotFoundError:
#         return Response(status_code=status.HTTP_404_NOT_FOUND)


@router.post("/users/add", status_code=status.HTTP_201_CREATED)
# @inject
async def add(
    user_service: Annotated[UserService, Depends(get_user_service)],
    # user_service: Annotated[UserService, Depends(Provide[Container.user_service])], 
):
    # print(f"add user called, id: {id(user_service)}, id: {id(user_service._repository)}, id: {id(user_service._repository.session)}")
    ret =  await user_service.create_user()
    return ret


# @router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
# @inject
# async def remove(
#     user_id: int,
#     user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
# ) -> Response:
#     try:
#         await user_service.delete_user_by_id(user_id)
#     except NotFoundError:
#         return Response(status_code=status.HTTP_404_NOT_FOUND)
#     else:
#         return Response(status_code=status.HTTP_204_NO_CONTENT)

from app.worker.app import process_async

@router.get("/status")
async def get_status():
    task = process_async.delay("hello")
    return {"status": "OK", "task_id": task.id}
