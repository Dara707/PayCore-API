from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database.connection import get_db
from app.models.wallet import Wallet
from app.models.user import User
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/wallets", tags=["Wallets"])

class WalletFundingRequest(BaseModel):
    amount: int = Field(gt=0, description="Amount in kobo")


@router.get("/me")
def get_my_wallet(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id
    ).first()

    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )

    return {
        "wallet_id": str(wallet.id),
        "user_id": str(wallet.user_id),
        "balance": wallet.balance,
        "currency": wallet.currency,
        "balance_in_naira": wallet.balance / 100
    }


@router.get("/balance")
def get_wallet_balance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id
    ).first()

    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )

    return {
        "balance": wallet.balance,
        "currency": wallet.currency,
        "balance_in_naira": wallet.balance / 100
    }
    

    
    
@router.post("/fund-test")
def fund_test_wallet(
    funding: WalletFundingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.core.config import settings

    if settings.ENVIRONMENT != "development":
        raise HTTPException(
            status_code=403,
            detail="Test funding is disabled"
        )

    wallet = db.query(Wallet).filter(
        Wallet.user_id == current_user.id
    ).with_for_update().first()

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )

    wallet.balance += funding.amount
    db.commit()
    db.refresh(wallet)

    return {
        "message": "Test funds added successfully",
        "amount_added": funding.amount,
        "new_balance": wallet.balance,
        "currency": wallet.currency
    }