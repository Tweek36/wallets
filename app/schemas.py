from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field, PositiveInt


class OperationType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class OperationRequest(BaseModel):
    operation_type: OperationType
    amount: PositiveInt = Field(..., description="Сумма операции в целых единицах")


class WalletResponse(BaseModel):
    wallet_id: UUID
    balance: int
