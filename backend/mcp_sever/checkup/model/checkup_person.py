from pydantic import BaseModel


class CheckupPersonResultDTO(BaseModel):
    checkup_id: str
    checkup_status: str | None
    checkup_type: str | None