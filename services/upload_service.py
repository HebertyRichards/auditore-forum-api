import time
from fastapi import UploadFile, Depends
from helpers.exceptions import AppException
from postgrest.exceptions import APIError
from config.supabase_client import get_supabase_admin


class UploadService:
    def __init__(self, supabase_admin=Depends(get_supabase_admin)):
        self.supabase_admin = supabase_admin

    async def upload_file(self, file: UploadFile) -> str:
        if not file or not file.filename:
            raise AppException(
                type="VALIDATION_ERROR", message="Nenhum arquivo fornecido para upload."
            )

        try:
            file_content = await file.read()

            file_path = (
                f"public/{int(time.time() * 1000)}-{file.filename.replace(' ', '_')}"
            )

            await self.supabase_admin.storage.from_("images").upload(
                path=file_path,
                file=file_content,
                file_options={
                    "content-type": file.content_type or "application/octet-stream",
                    "upsert": "false",
                },
            )

            public_url = self.supabase_admin.storage.from_("images").get_public_url(file_path)

            if not public_url:
                raise AppException(
                    "STORAGE_ERROR", "Não foi possível obter a URL pública do arquivo."
                )

            return public_url

        except APIError as e:
            raise AppException(
                type="STORAGE_ERROR", message="Falha ao fazer upload do arquivo."
            )
        except Exception as e:
            raise AppException(
                type="INTERNAL_SERVER_ERROR", message="Ocorreu um erro interno no servidor."
            )

    async def delete_file(self, public_url: str) -> None:
        try:
            bucket_name = "images"
            search_string = f"/{bucket_name}/"

            start_index = public_url.find(search_string)
            if start_index == -1:
                return

            file_path = public_url[start_index + len(search_string) :]
            await self.supabase_admin.storage.from_(bucket_name).remove([file_path])

        except Exception:
            return
