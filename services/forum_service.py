import asyncio
from helpers.exceptions import AppException
from postgrest.exceptions import APIError
from fastapi import Depends
from config.supabase_client import get_supabase, get_supabase_admin


class ForumService:
    def __init__(
        self,
        supabase=Depends(get_supabase),
        supabase_admin=Depends(get_supabase_admin),
    ):
        self.supabase = supabase
        self.supabase_admin = self.supabase_admin = supabase_admin

    async def get_forum_stats(self):
        try:
            members_res = await (
                self.supabase.from_("profiles")
                .select("*", count="exact", head=True)
                .execute()
            )

            topics_res = await (
                self.supabase.from_("topicos")
                .select("*", count="exact", head=True)
                .execute()
            )
            comments_res = await (
                self.supabase.from_("comentarios")
                .select("*", count="exact", head=True)
                .execute()
            )
            newest_member_res = await (
                self.supabase.from_("profiles")
                .select("username, role, joined_at, avatar_url, status")
                .order("joined_at", desc=True)
                .limit(1)
                .single()
                .execute()
            )

            return {
                "activeMembers": members_res.count or 0,
                "totalTopics": topics_res.count or 0,
                "totalPosts": (topics_res.count or 0) + (comments_res.count or 0),
                "newestMember": newest_member_res.data,
            }
        except APIError as e:
            raise AppException(
                type="DATABASE_ERROR",
                message="Não foi possível buscar as estatísticas do fórum.",
            )
        except Exception as e:
            raise AppException(
                type="INTERNAL_SERVER_ERROR",
                message="Ocorreu um erro inesperado no servidor.",
            )

    async def get_recent_posts(self, limit: int = 10):
        try:
            response = await self.supabase_admin.rpc(
                "get_recent_posts", params={"post_limit": limit}
            ).execute()

            return response.data
        except APIError as e:
            raise AppException(
                type="DATABASE_ERROR",
                message="Não foi possível buscar os posts.",
            )
        except Exception as e:
            raise AppException(
                type="INTERNAL_SERVER_ERROR",
                message="Ocorreu um erro inesperado no servidor.",
            )

    async def get_last_registration_user(self):
        try:
            response = await (
                self.supabase.from_("profiles")
                .select("username, role, avatar_url, location, joined_at, status")
                .order("joined_at", desc=True)
                .limit(1)
                .execute()
            )
            if not response.data:
                return None
            return response.data[0]
        except APIError as e:
            raise AppException(
                "DATABASE_ERROR", f"Erro ao buscar o último usuário: {e.message}"
            )
        except Exception as e:
            raise AppException(
                "INTERNAL_SERVER_ERROR",
                f"Erro inesperado ao buscar o último usuário: {str(e)}",
            )

    async def get_forum_data(self):
        try:
            results = await asyncio.gather(
                self.get_forum_stats(),
                self.get_recent_posts(),
                self.get_last_registration_user(),
            )
    
            return {
                "stats": results[0],
                "recent_posts": results[1],
                "last_user": results[2],
            }

        except Exception as e:
            if isinstance(e, AppException):
                raise
            raise AppException(
                type="INTERNAL_SERVER_ERROR",
                message=f"Erro ao buscar os dados do painel: {str(e)}",
            )

