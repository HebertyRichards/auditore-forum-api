from services.forum_service import ForumService
from fastapi import APIRouter, Depends, status
from schemas.forum_schemas import ForumStats, RecentPost, LastRegistredUser, DashboardData
from typing import List

forum_tag_metadata = {
    "name": "Fórum",
    "description": "Endpoints para informações e estatísticas gerais do fórum.",
}

forum_routes = APIRouter(prefix="/forum", tags=[forum_tag_metadata["name"]])


@forum_routes.get(
    "/stats",
    response_model=ForumStats,
    status_code=status.HTTP_200_OK,
    summary="Obtém estatísticas do fórum",
)
async def get_stats(
    forum_service: ForumService = Depends(),
):
    return await forum_service.get_forum_stats()


@forum_routes.get(
    "/posts/recent",
    response_model=List[RecentPost],
    status_code=status.HTTP_200_OK,
    summary="Obtém os posts mais recentes",
)
async def get_posts_recent(
    forum_service: ForumService = Depends(),
):
    return await forum_service.get_recent_posts()


@forum_routes.get(
    "/last-registration",
    response_model=LastRegistredUser,
    status_code=status.HTTP_200_OK,
    summary="Mostra o último usuário registrado",
)
async def get_last_registration_user(
    forum_service: ForumService = Depends(),
):
    return await forum_service.get_last_registration_user()


@forum_routes.get(
    "/data",
    response_model=DashboardData,
    status_code=status.HTTP_200_OK,
    summary="Obtém os dados consolidados da página inicial do fórum",
)
async def get_dashboard_route(
    forum_service: ForumService = Depends(),
):
    return await forum_service.get_forum_data()

