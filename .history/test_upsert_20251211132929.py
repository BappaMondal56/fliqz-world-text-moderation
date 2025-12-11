# test_dynamic_upsert.py

from dynamic_upsert import dynamic_upsert

# -------------------------
# 1️⃣ FIRST → INSERT TEST
# -------------------------
insert_payload = {
    "tabel_name": "streme",
    "primary_key": "stream_id",
    "key_value": 70,
    "message": "hello nani!!"
}
is_personal = False
is_minor = False
success, status = dynamic_upsert(insert_payload, personal=is_personal, minor=is_minor)
print("INSERT TEST:", success, status)


# # -------------------------
# # 2️⃣ SECOND → UPDATE TEST
# # -------------------------
# update_payload = {
#     "tabel_name": "streme",
#     "primary_key": "stream_id",
#     "key_value": 69,  # same ID as insert
#     "message": "updated message",  # <-- updated value
#     "status": "active"             # <-- additional column if your table has it
# }

# success, status = dynamic_upsert(update_payload)
# print("UPDATE TEST:", success, status)
