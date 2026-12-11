from enum import Enum
from typing import cast


class ClientType(str,Enum):
    CHECKUP_PEIS = ("check_peis","CheckPeis")

    def __new__(cls,code: str, label: str) -> "ClientType":
        member = cast("ClientType",str.__new__(cls,code))
        member._value_ = code
        member.code = code
        member.label = label
        return member

    code: str
    label: str