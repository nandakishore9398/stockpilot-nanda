from backend.app.core.security import (
    create_access_token,
    decode_access_token
)

token = create_access_token(1)

print("TOKEN:", token)

payload = decode_access_token(token)

print("PAYLOAD:", payload)
print("USER ID:", payload["sub"])