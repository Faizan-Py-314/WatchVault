from pathlib import Path
import httpx


class WatchVaultClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000", token: str = "") -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    async def login(self, username: str, password: str) -> str:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=20.0) as client:
            res = await client.post("/auth/login", data={"username": username, "password": password})
            res.raise_for_status()
            self.token = res.json()["access_token"]
            return self.token

    async def list_content(self) -> list[dict]:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=20.0) as client:
            res = await client.get("api/content", headers=self._headers())
            res.raise_for_status()
            return res.json()

    async def create_content(
        self,
        *,
        title: str,
        description: str,
        categories: str,
        rating: str,
        poster_file: Path | None = None,
    ) -> dict:
        data = {
            "title": title,
            "description": description,
            "categories": categories,
            "rating": rating,
        }
        files = None
        handle = None
        try:
            if poster_file and poster_file.exists():
                handle = poster_file.open("rb")
                files = {"file": (poster_file.name, handle, "application/octet-stream")}
            async with httpx.AsyncClient(base_url=self.base_url, timeout=30.0) as client:
                res = await client.post("api/content", headers=self._headers(), data=data, files=files)
                res.raise_for_status()
                return res.json()
        finally:
            if handle:
                handle.close()

    async def create_character(
        self,
        content_id: int,
        *,
        name: str,
        description: str,
        protagonist: str,
        avatar_file: Path | None = None,
    ) -> dict:
        data = {
            "name": name,
            "description": description,
            "protagonist": protagonist,
        }
        files = None
        handle = None
        try:
            if avatar_file and avatar_file.exists():
                handle = avatar_file.open("rb")
                files = {"file": (avatar_file.name, handle, "application/octet-stream")}
            async with httpx.AsyncClient(base_url=self.base_url, timeout=30.0) as client:
                res = await client.post(
                    f"api/content/{content_id}/characters",
                    headers=self._headers(),
                    data=data,
                    files=files,
                )
                res.raise_for_status()
                return res.json()
        finally:
            if handle:
                handle.close()
