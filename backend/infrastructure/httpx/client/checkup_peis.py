from typing import Any

from httpx import AsyncClient

from backend.infrastructure.httpx.dto.checkup_peis import CheckupPeisPersonDTO


class CheckupPeisClient:

    def __init__(self, http_client: AsyncClient) -> None:
        self._http_client = http_client

    async def sys_login(self, username: str, password: str, base_url: str) -> str:
        params = {
            "username": username,
            "password": password,
        }
        response = await self._http_client.post(
            f"{base_url}/sys/login",
            headers={"Content-Type": "application/json"},
            json=params,
        )
        response.raise_for_status()
        data = response.json()
        return data["result"]["token"]

    async def get_checkup_peis(self, token: str, sql_check_id: str, base_url: str) -> CheckupPeisPersonDTO:
        params = {
            "id": sql_check_id,
        }
        response = await self._http_client.get(
            f"{base_url}/peis/singleCheckinfo/queryById",
            headers={"Content-Type": "application/json", "X-Access-Token": f"{token}"},
            params=params,
        )
        response.raise_for_status()
        data = response.json()
        return CheckupPeisPersonDTO(**data["result"])