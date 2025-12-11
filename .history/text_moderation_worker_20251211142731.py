# test_worker_step1.py

from detect_pii import detect_personal_info
from detect_child_safety import moderation_llama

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


if __name__ == "__main__":
    # Hard-coded Redis-like payload
    fake_payload = {
        "tabel_name": "stream",
        "primary_key": "stream_id",
        "key_value": 69,
        "message": "Call me at nine eight seven six five four three two one zero"
    }

    process_redis_message(fake_payload)
