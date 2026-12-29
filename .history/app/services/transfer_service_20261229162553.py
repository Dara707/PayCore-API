import hashlib
import json

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.transaction import Transaction
from app.models.ledger import Ledger
from app.models.idempotency import Idempotency


def transfer_funds(
    db: Session,
    sender_user_id,
    receiver_wallet_id,
    amount: int,
    idempotency_key: str,
    description: str | None = None
):
    if amount <= 0:
        raise HTTPException(400, "Amount must be greater than zero")

    # Create a hash of the request
    request_data = {
        "receiver_wallet_id": str(receiver_wallet_id),
        "amount": amount,
        "description": description
    }

    request_hash = hashlib.sha256(
        json.dumps(request_data, sort_keys=True).encode()
    ).hexdigest()

    try:
        # Lock the sender's wallet
        sender = db.execute(
            select(Wallet)
            .where(Wallet.user_id == sender_user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not sender:
            raise HTTPException(404, "Sender wallet not found")

        # Check existing idempotency record
        existing = db.query(Idempotency).filter(
            Idempotency.user_id == sender_user_id,
            Idempotency.idempotency_key == idempotency_key
        ).with_for_update().first()

        if existing:
            if existing.request_hash != request_hash:
                raise HTTPException(
                    409,
                    "Idempotency key reused with different request"
                )

            if existing.status == "completed":
                return json.loads(existing.response_data)

            raise HTTPException(
                409,
                "This transfer is already being processed"
            )

        # Reserve the idempotency key
        record = Idempotency(
            user_id=sender_user_id,
            idempotency_key=idempotency_key,
            request_hash=request_hash,
            status="processing"
        )

        db.add(record)
        db.flush()

        # Lock receiver's wallet
        receiver = db.execute(
            select(Wallet)
            .where(Wallet.id == receiver_wallet_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not receiver:
            raise HTTPException(404, "Receiver wallet not found")

        if sender.id == receiver.id:
            raise HTTPException(400, "Cannot transfer to yourself")

        if sender.currency != receiver.currency:
            raise HTTPException(400, "Currency mismatch")

        if sender.balance < amount:
            raise HTTPException(400, "Insufficient wallet balance")

        # Update balances
        sender.balance -= amount
        receiver.balance += amount

        # Create transaction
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

        # Create ledger entries
        db.add_all([
            Ledger(
                transaction_id=transaction.id,
                wallet_id=sender.id,
                entry_type="debit",
                amount=amount
            ),
            Ledger(
                transaction_id=transaction.id,
                wallet_id=receiver.id,
                entry_type="credit",
                amount=amount
            )
        ])

        # Store response in idempotency record
        response = {
            "id": str(transaction.id),
            "sender_wallet_id": str(sender.id),
            "receiver_wallet_id": str(receiver.id),
            "amount": amount,
            "currency": sender.currency,
            "status": "completed",
            "description": description,
            "created_at": transaction.created_at.isoformat()
                if transaction.created_at else None
        }

        record.status = "completed"
        record.response_data = json.dumps(response)

        db.commit()

        return response

    except Exception:
        db.rollback()
        raise