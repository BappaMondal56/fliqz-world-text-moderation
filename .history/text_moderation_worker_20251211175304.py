import redis
import json
import time
import requests
from dynamic_upsert import dynamic_upsert
from config import REDIS_HOST, REDIS_PORT, REDIS_DB, TEXT_QUEUE, REDIS_BRPOP_TIMEOUT
from detect_pii import detect_personal_info
from detect_child_safety import moderation_llama

# Redis client
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

def process_redis_message(payload: dict):
    """
    Step 1: Only test receiving Redis payload,
    detecting PII, and printing results.
    No Redis, no DB, no LLaMA.
    """
    text = payload.get("text") or payload.get("message") or ""
    
    print("\n──────────────────────────────────────────────")
    print("🔍 Message received:", text)

    # 1. PII detection
    pii_flag = detect_personal_info(text)
    print("📄 PII detected:", pii_flag)

    # 2. child safety flag 
    minor_check = moderation_llama(text)
    print("🤖 Child-safety:", minor_check)
    if minor_check == "UNSAFE":
        minor_flag = True
    else:
        minor_flag = False

    # 3. Show what dynamic_upsert() will receive
    print("📦 Final data prepared for DB:")
    print({
        "payload": payload,
        "is_personal_details_detected": pii_flag,
        "is_minor_message_detected": minor_flag
    })
    print("──────────────────────────────────────────────\n")

    # 4. DB Upsert (insert new message or update existing)
    success, status = dynamic_upsert(
        payload,
        personal=pii_flag,
        minor=minor_flag
    )
    if success:
        print(f"✅ Upsert successful: {status}\n")
    else:
        print(f"❌ Upsert FAILED: {status}\n")

def worker_loop():
    print("🚀 Text Moderation Worker started, waiting for messages, Listening to Redis: ", TEXT_QUEUE)
    while True:
        try:
            # Blocking pop from Redis list
            item = r.blpop(TEXT_QUEUE, timeout=REDIS_BRPOP_TIMEOUT)
            if item:
                _, message = item
                payload = json.loads(message)
                process_redis_message(payload)
            else:
                # Timeout occurred, can perform other tasks or just continue
                continue
        except Exception as e:
            print(f"❌ Error in worker loop: {e}")
            time.sleep(1)  # brief pause before retrying

        process_redis_message(payload)   

if __name__ == "__main__":
    # Hard-coded Redis-like payload
    fake_payload = {
        "tabel_name": "stream",
        "primary_key": "stream_id",
        "key_value": 69,
        "message": "Hey kiddo, Send me your pics!"
    }

    process_redis_message(fake_payload)
