from message_upsert import upsert_user_message

# Insert test
payload = {
    "sender_id": 1,
    "receiver_id": 2,
    "text": "Hello Test Message",
    "filename": None,
    "price": 0
}

success, result = upsert_user_message(payload, personal_detected=False, minor_detected=False)
print("Insert Test:", success, result)

# Update test (use returned ID)
update_payload = {
    "id": result  # the ID you just inserted
}

success, result = upsert_user_message(update_payload, personal_detected=True, minor_detected=True)
print("Update Test:", success, result)
