import redis
import json
import time
import requests
from dynamic_update import dynamic_update
from config import REDIS_HOST, REDIS_PORT, REDIS_DB, TEXT_QUEUE, REDIS_BRPOP_TIMEOUT
from detect_pii import detect_personal_info
from detect_child_safety import moderation_llama

# Redis client
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

def process_redis_message(payload: dict):
    
    text = payload.get("text") or payload.get("message") or ""
    
    print("\n──────────────────────────────────────────────")
    print("🔍 Message received:", text)

    # 1. PII detection
    pii_flag = detect_personal_info(text)
    print("📄 PII detected:", pii_flag)

    # 2. child safety flag 
    minor_check = moderation_llama(text)
    print("🤖 Child-safety:", minor_check)
    minor_flag = (minor_check == "UNSAFE")
    

    # 3. Info summary
    print("📦 Final data prepared for DB:")
    print({
        "payload": payload,
        "is_personal_details_detected": pii_flag,
        "is_minor_message_detected": minor_flag
    })
    print("──────────────────────────────────────────────\n")

    # 4. DB Upsert (insert new message or update existing)
    success, status = dynamic_update(
        payload,
        personal=pii_flag,
        minor=minor_flag
    )
    if success:
        print(f"✅ Upsert successful: {status}\n")
    else:
        print(f"❌ Upsert FAILED: {status}\n")



def worker_loop():
    print("🚀 Text Moderation Worker started — Listening to Redis:", TEXT_QUEUE)

    while True:
        try:
            item = r.blpop(TEXT_QUEUE, timeout=REDIS_BRPOP_TIMEOUT)

            # No new message (timeout)
            if not item:
                continue

            _, message = item

            # Parse JSON
            try:
                payload = json.loads(message)
            except json.JSONDecodeError:
                print("⚠️ Invalid JSON:", message)
                continue   

            # Process message ONCE
            process_redis_message(payload)

        except Exception as e:
            print(f"❌ Error in worker loop: {e}")
            time.sleep(1)  # avoid tight crash-loop

if __name__ == "__main__":
    worker_loop()
