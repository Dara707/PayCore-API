from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class TransferCreate(BaseModel):
    receiver_wallet_id: UUID
    amount: int = Field(gt=0, description="Amount in kobo")
    description: str | None = Field(
        default=None,
        max_length=255
    )


class TransactionResponse(BaseModel):
    id: UUID
    sender_wallet_id: UUID
    receiver_wallet_id: UUID
    amount: int
    currency: str
    status: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)