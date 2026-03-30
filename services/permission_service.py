from helpers.exceptions import AppException
from postgrest.exceptions import APIError
from fastapi import Depends
from config.supabase_client import get_supabase


class PermissionService:
    def __init__(self, supabase=Depends(get_supabase)):
        self.supabase = supabase

    async def check_topic_creation_permission(
        self, author_id: str, category_slug: str
    ) -> bool:
        try:
            response = await self.supabase.rpc(
                "can_create_topic",
                params={"p_user_id": author_id, "p_category_slug": category_slug},
            ).execute()

            return response.data
        except APIError as e:
            raise AppException(
                type="DATABASE_ERROR",
                message=f"Não foi possível verificar a permissão: {e.message}",
            )
        except Exception as e:
            raise AppException(
                type="INTERNAL_SERVER_ERROR",
                message=f"Ocorreu um erro inesperado: {str(e)}",
            )

    async def check_comment_creation_permission(
        self, author_id: str, topic_id: int
    ) -> bool:
        try:
            response = await self.supabase.rpc(
                "can_create_comment",
                params={"p_user_id": author_id, "p_topic_id": topic_id},
            ).execute()

            return response.data

        except APIError as e:
            raise AppException(
                type="DATABASE_ERROR",
                message=f"Não foi possível verificar a permissão: {e.message}",
            )
        except Exception as e:
            raise AppException(
                type="INTERNAL_SERVER_ERROR",
                message=f"Ocorreu um erro inesperado: {str(e)}",
            )
