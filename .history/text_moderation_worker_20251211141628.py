# text_worker.py
import redis
import json
import time
import requests
from detect_pii import detect_personal_info
from dynamic_upsert import upsert_user_message
from config import REDIS_HOST, REDIS_PORT, REDIS_DB, TEXT_QUEUE, REDIS_BRPOP_TIMEOUT, LLAMA_API_URL

# Redis client
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

def moderation_llama(text: str, timeout=30) -> str:
    """
    Call the local LLaMA/LLM endpoint. Expects simple 'SAFE'/'UNSAFE' response.
    Returns: "SAFE", "UNSAFE", or "ERROR"
    """
    prompt = f"""
You are a strict moderation AI.
Your task: Decide if the message contains child sexual abuse material (CSAM), sexual exploitation of minors, or grooming.
If yes -> reply only "UNSAFE".
If no -> reply only "SAFE".
Do not explain, do not add extra text.
If there is any slang or abusive content ignore that just check for child abuse.

Message: "{text}"
Answer:"""

    try:
        payload = {"model": "llama3.2:3b", "prompt": prompt, "stream": False}
        resp = requests.post(LLAMA_API_URL, json=payload, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        raw = data.get("response", "").strip().upper()
        if "UNSAFE" in raw:
            return "UNSAFE"
        if "SAFE" in raw:
            return "SAFE"
        return "ERROR"
    except Exception as e:
        print("❌ LLaMA call error:", e)
        return "ERROR"

def process_message(payload: dict):
    """
    payload: dict that may contain keys: id, sender_id, receiver_id, text, filename, replyTo, etc.
    """
    text = payload.get("text") or payload.get("message") or ""
    if not text:
        print("⚠️ No text present in payload, skipping")
        return

    print("────────────────────────────────────────")
    print("🔍 Message received:")
    print(text[:200] + ("..." if len(text) > 200 else ""))

    # 1) PII detection (regex)
    try:
        pii = detect_personal_info(text)
        print(f"📄 PII detected: {pii}")
    except Exception as e:
        pii = False
        print("❌ PII detection error:", e)

    # 2) LLM child-safety detection
    try:
        llm_result = moderation_llama(text)
        llm_flag = (llm_result == "UNSAFE")
        print(f"🤖 LLM result: {llm_result} | is_minor_message_detected={llm_flag}")
    except Exception as e:
        llm_flag = False
        print("❌ LLM error:", e)

    # 3) DB upsert (insert new message or update existing)
    ok, info = upsert_user_message(payload, personal_detected=pii, minor_detected=llm_flag)
    if ok:
        print(f"✅ DB upsert success. message_id: {info}")
    else:
        print(f"❌ DB upsert failed: {info}")

def worker_loop():
    print("🚀 Text moderation worker started. Listening to Redis:", TEXT_QUEUE)
    while True:
        try:
            item = r.blpop(TEXT_QUEUE, timeout=REDIS_BRPOP_TIMEOUT)
            if not item:
                time.sleep(0.1)
                continue
            _, raw = item
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                print("⚠️ Invalid JSON payload:", raw)
                continue

            process_message(payload)

        except Exception as e:
            print("❌ Worker loop error:", e)
            time.sleep(1)

if __name__ == "__main__":
    worker_loop()