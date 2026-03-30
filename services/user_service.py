from helpers.exceptions import AppException
from postgrest.exceptions import APIError
from fastapi import Depends
from config.supabase_client import get_supabase


class UserService:
    def __init__(self, supabase=Depends(get_supabase)):
        self.supabase = supabase

    async def get_all_profiles(self, page: int, limit: int):
        try:
            from_range = (page - 1) * limit
            to_range = from_range + limit - 1

            count_response = await (
                self.supabase.from_("profiles").select("*", count="exact", head=True).execute()
            )
            total_count = count_response.count or 0

            response = await (
                self.supabase.from_("profiles")
                .select(
                    "username, role, joined_at, last_login, avatar_url, mensagens_count"
                )
                .range(from_range, to_range)
                .execute()
            )
            data = response.data or []

            if not data and page > 1:
                raise AppException("NOT_FOUND", "Nenhum perfil encontrado nesta página.")

            return {"data": data, "total_count": total_count}

        except APIError as e:
            raise AppException("DATABASE_ERROR", f"Erro ao buscar perfis: {e.message}")
        except Exception as e:
            raise AppException(
                "INTERNAL_SERVER_ERROR", f"Erro inesperado ao buscar perfis: {str(e)}"
            )

    async def get_user_id_by_username(self, username: str):
        try:
            response = await (
                self.supabase.from_("profiles")
                .select("id")
                .eq("username", username)
                .single()
                .execute()
            )
            if not response.data:
                raise AppException("NOT_FOUND", "Usuário não encontrado.")
            return response.data["id"]
        except APIError as e:
            raise AppException("DATABASE_ERROR", f"Erro ao buscar o usuário: {e.message}")
        except Exception as e:
            if isinstance(e, AppException):
                raise
            raise AppException(
                "INTERNAL_SERVER_ERROR", f"Erro inesperado ao buscar o usuário: {str(e)}"
            )
