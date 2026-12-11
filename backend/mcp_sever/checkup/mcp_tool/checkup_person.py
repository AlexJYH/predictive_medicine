from httpx import AsyncClient

from backend.common.config.manager import get_config
from backend.common.config.model.client import ClientSetting
from backend.common.enums.client import ClientType
from backend.infrastructure.httpx.client.checkup_peis import CheckupPeisClient
from backend.mcp_sever.checkup.model.checkup_person import CheckupPersonResultDTO

async def get_checkup_person_info(checkup_id:str) -> CheckupPersonResultDTO:
    clients = get_config(ClientSetting).clients
    checkup_client = next(client for client in clients if client.client_name == ClientType.CHECKUP_PEIS)
    if not checkup_client:
        raise ValueError("this client is not exist")
    async with AsyncClient(timeout=10.0) as http_client:
        peis = CheckupPeisClient(http_client)
        token = await peis.sys_login(
            username=checkup_client.client_username,
            password=checkup_client.client_password,
            base_url=checkup_client.client_url,
        )
        person = await peis.get_checkup_peis(
            token=token,
            sql_check_id=checkup_id,
            base_url=checkup_client.client_url,
        )
    return CheckupPersonResultDTO(
        checkup_id=person.checkup_id,
        checkup_status=person.checkup_status,
        checkup_type=person.checkup_type,
    )