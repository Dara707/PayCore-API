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
from fastapi import HTTPException
from uuid import UUID

router = APIRouter(prefix="/transfers", tags=["Transfers"])


@router.post("/", response_model=TransactionResponse, status_code=201)
def create_transfer(
    transfer_data: TransferCreate,
    idempotency_key: str = Header(
        alias="Idempotency-Key",
        min_length=1,
        max_length=255
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return transfer_funds(
        db=db,
        sender_user_id=current_user.id,
        receiver_wallet_id=transfer_data.receiver_wallet_id,
        amount=transfer_data.amount,
        description=transfer_data.description,
        idempotency_key=idempotency_key
    )
    
@router.get("/history")
def get_transaction_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    # Find the user's wallet
    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id
    ).first()

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )

    # Get transactions sent or received by the user
    transactions = db.query(Transaction).filter(
        (Transaction.sender_wallet_id == wallet.id) |
        (Transaction.receiver_wallet_id == wallet.id)
    ).order_by(
        Transaction.created_at.desc()
    ).offset(skip).limit(limit).all()

    total = db.query(Transaction).filter(
        (Transaction.sender_wallet_id == wallet.id) |
        (Transaction.receiver_wallet_id == wallet.id)
    ).count()

    return {
        "total_transactions": total,
        "skip": skip,
        "limit": limit,
        "transactions": [
            {
                "transaction_id": str(tx.id),
                "sender_wallet_id": str(tx.sender_wallet_id),
                "receiver_wallet_id": str(tx.receiver_wallet_id),
                "amount": tx.amount,
                "amount_in_naira": tx.amount / 100,
                "currency": tx.currency,
                "status": tx.status,
                "description": tx.description,
                "created_at": tx.created_at
            }
            for tx in transactions
        ]
    }
    
@router.get("/{transaction_id}")
def get_transaction_details(
    transaction_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id
    ).first()

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )

    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        (
            (Transaction.sender_wallet_id == wallet.id) |
            (Transaction.receiver_wallet_id == wallet.id)
        )
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return {
        "transaction_id": str(transaction.id),
        "sender_wallet_id": str(transaction.sender_wallet_id),
        "receiver_wallet_id": str(transaction.receiver_wallet_id),
        "amount": transaction.amount,
        "amount_in_naira": transaction.amount / 100,
        "currency": transaction.currency,
        "status": transaction.status,
        "description": transaction.description,
        "created_at": transaction.created_at
    }