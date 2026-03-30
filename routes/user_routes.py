from fastapi import APIRouter, Depends, status, Query
from schemas.user_schemas import AllUserResponse
from services.user_service import UserService

user_tag_metadata = {
    "name": "Usuários",
    "description": "Endpoints para gerenciar usuários.",
}

user_routes = APIRouter(prefix="/user", tags=[user_tag_metadata["name"]])


@user_routes.get(
    "/user/all",
    response_model=AllUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Obtém uma lista paginada de todos os perfis de usuário",
)
async def get_all_users(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user_service: UserService = Depends(),
):
    return await user_service.get_all_profiles(page=page, limit=limit)
