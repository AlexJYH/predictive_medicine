from backend.common.model.contract_model import ContractModel


class ClientConfig(ContractModel):
    client_name: str
    client_url: str
    client_username: str
    client_password: str

class ClientSetting(ContractModel):
    __config_key__ = 'client'
    clients: list[ClientConfig]
