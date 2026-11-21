from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

import json
import os

# Inputs JSON object, outputs bytes
def encrypt_json(
    data: dict | list,
    master_password: str,
    salt: bytes = None
) -> bytes:
    
    if salt is None:
        salt = os.urandom(16)

    # Derive 32-byte key (same size as AES-256 key)
    kdf = Argon2id(
        salt=salt,
        length=32,
        iterations=3,
        lanes=4, # degree of parallelism = 2 x number of CPU cores
        memory_cost=65536, # 64 MiB memory cost
    )
    key = kdf.derive(master_password.encode("utf-8")) # Encodes MP string to UTF-8 bytes
    
    # Serialise JSON to bytes
    json_bytes = json.dumps(
        data, 
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, json_bytes, None)
    
    return salt + ciphertext + nonce


# Inputs bytes, outputs JSON object
def decrypt_passman(
    encrypted_bytes: bytes,
    input_password: str,
) -> dict | list:
    
    # Extract components
    salt = encrypted_bytes[:16]
    ciphertext = encrypted_bytes[16:-12]
    nonce = encrypted_bytes[-12:]
    
    # Parameters must match encrypt_json()
    kdf = Argon2id(
        salt=salt,
        length=32,
        iterations=3,
        lanes=4, # degree of parallelism = 2 x number of CPU cores
        memory_cost=65536, # 64 MiB memory cost
    )
    key = kdf.derive(input_password.encode("utf-8")) # Encodes MP string to UTF-8 bytes
    
    # Verifying the key
    try:
        aesgcm = AESGCM(key)
        json_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        return json.loads(json_bytes.decode("utf-8")) # Back to plaintext
    
    except InvalidTag:
        raise ValueError("Wrong master password / corrupted file")