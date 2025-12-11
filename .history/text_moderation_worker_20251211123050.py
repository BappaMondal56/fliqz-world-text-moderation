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