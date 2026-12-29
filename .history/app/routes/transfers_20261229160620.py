from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session


from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.transaction import TransferCreate, TransactionResponse
from app.services.transfer_service import transfer_funds
from app.models.wallet import Wallet
from app.models.transaction import Transaction
from fastapi import Query
from uuid import UUID

router = APIRouter(prefix="/transfers", tags=["Transfers"])


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=201
)
def create_transfer(
    transfer_data: TransferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    transaction = transfer_funds(
        db=db,
        sender_user_id=current_user.id,
        receiver_wallet_id=transfer_data.receiver_wallet_id,
        amount=transfer_data.amount,
        description=transfer_data.description
    )

    return transaction

