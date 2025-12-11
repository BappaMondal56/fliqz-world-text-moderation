# db_helpers.py
from datetime import datetime
from database import get_db
from model import UserMessage
from sqlalchemy.exc import SQLAlchemyError

def upsert_user_message(payload: dict,
                        personal_detected: bool,
                        minor_detected: bool):
    """
    If payload contains 'id' (existing message id), update flags.
    Otherwise insert a new row using sender/receiver/message info.
    Returns tuple (success: bool, row_id or error)
    """
    db_gen = get_db()
    db = next(db_gen)
    try:
        msg_id = payload.get("id")
        now = datetime.now()
        if msg_id:
            # Try update existing row by primary id
            q = db.query(UserMessage).filter(UserMessage.id == int(msg_id))
            existing = q.first()
            if existing:
                q.update({
                    "is_personal_details_detected": 1 if personal_detected else 0,
                    "is_minor_message_detected": 1 if minor_detected else 0,
                    "updated_at": now
                })
                db.commit()
                return True, existing.id
            # If no existing row, fall through to insert using the payload fields
        # Insert new row
        sender_id = payload.get("sender_id", 0) or 0
        receiver_id = payload.get("receiver_id", 0) or 0
        replyTo = payload.get("replyTo", 0) or 0
        message_text = payload.get("text") or payload.get("message") or ""
        isAttached = 1 if payload.get("filename") else 0

        new_msg = UserMessage(
            sender_id=sender_id,
            receiver_id=receiver_id,
            replyTo=replyTo,
            message=message_text,
            isSeen=0,
            isAttached=isAttached,
            price=payload.get("price"),
            created_at=now,
            updated_at=now,
            is_personal_details_detected=1 if personal_detected else 0,
            is_minor_message_detected=1 if minor_detected else 0
        )
        db.add(new_msg)
        db.commit()
        db.refresh(new_msg)
        return True, new_msg.id

    except SQLAlchemyError as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()