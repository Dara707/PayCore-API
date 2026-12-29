from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.wallet import Wallet
from app.models.transaction import Transaction
from app.models.ledger import Ledger

import hashlib
import json

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.models.idempotency import Idempotency

def transfer_funds(
    db: Session,
    sender_user_id,
    receiver_wallet_id,
    amount: int,
    description: str | None = None
):
    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Transfer amount must be greater than zero"
        )

    # Find sender's wallet
    sender = db.execute(
        select(Wallet)
        .where(Wallet.user_id == sender_user_id)
        .with_for_update()
    ).scalar_one_or_none()

    if not sender:
        raise HTTPException(
            status_code=404,
            detail="Sender wallet not found"
        )

    # Find and lock receiver's wallet
    receiver = db.execute(
        select(Wallet)
        .where(Wallet.id == receiver_wallet_id)
        .with_for_update()
    ).scalar_one_or_none()

    if not receiver:
        raise HTTPException(
            status_code=404,
            detail="Receiver wallet not found"
        )

    if sender.id == receiver.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot transfer money to yourself"
        )

    if sender.currency != receiver.currency:
        raise HTTPException(
            status_code=400,
            detail="Wallet currencies do not match"
        )

    if sender.balance < amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient wallet balance"
        )

    try:
        # Update wallet balances
        sender.balance -= amount
        receiver.balance += amount

        # Create transaction record
        transaction = Transaction(
            sender_wallet_id=sender.id,
            receiver_wallet_id=receiver.id,
            amount=amount,
            currency=sender.currency,
            status="completed",
            description=description
        )

        db.add(transaction)
        db.flush()

        # Record sender's debit
        debit = Ledger(
            transaction_id=transaction.id,
            wallet_id=sender.id,
            entry_type="debit",
            amount=amount
        )

        # Record receiver's credit
        credit = Ledger(
            transaction_id=transaction.id,
            wallet_id=receiver.id,
            entry_type="credit",
            amount=amount
        )

        db.add_all([debit, credit])
        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise