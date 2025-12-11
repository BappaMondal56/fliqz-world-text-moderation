# model.py
from sqlalchemy import Column, Integer, BigInteger, Text, Boolean, TIMESTAMP
from database import Base
from sqlalchemy.dialects.mysql import TINYINT

class UserMessage(Base):
    __tablename__ = "user_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(BigInteger, nullable=False)
    receiver_id = Column(BigInteger, nullable=False)
    replyTo = Column(Integer, nullable=False, default=0)
    message = Column(Text, nullable=True)
    isSeen = Column(TINYINT(1), default=0, nullable=False)
    isAttached = Column(TINYINT(1), default=0, nullable=False)
    price = Column("price",  # keep name as in schema
                   )  # we won't use strong typing for price here because your schema has double; SQLAlchemy will still accept updates
    created_at = Column(TIMESTAMP, nullable=True)
    updated_at = Column(TIMESTAMP, nullable=True)
    is_personal_details_detected = Column(TINYINT(1), default=0, nullable=False)
    is_minor_message_detected = Column(TINYINT(1), default=0, nullable=False)