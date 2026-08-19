from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

SALT_SIZE = 16
KEY_SIZE = 32   # AES-256
IV_SIZE = 16

def derive_key(password: str, salt: bytes) -> bytes:
    """Turn a human password into a proper AES key using PBKDF2."""
    return PBKDF2(password, salt, dkLen=KEY_SIZE, count=100000)

def encrypt_message(message: str, password: str) -> bytes:
    """
    Encrypts a text message using AES (CBC mode) with a password.
    Returns: salt + iv + ciphertext, all combined as bytes.
    """
    salt = get_random_bytes(SALT_SIZE)
    key = derive_key(password, salt)
    iv = get_random_bytes(IV_SIZE)

    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(message.encode('utf-8'), AES.block_size))

    return salt + iv + ciphertext

def decrypt_message(data: bytes, password: str) -> str:
    """
    Reverses encrypt_message(). Takes the combined salt+iv+ciphertext bytes
    and the same password, returns the original text message.
    """
    salt = data[:SALT_SIZE]
    iv = data[SALT_SIZE:SALT_SIZE + IV_SIZE]
    ciphertext = data[SALT_SIZE + IV_SIZE:]

    key = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_padded = cipher.decrypt(ciphertext)
    decrypted = unpad(decrypted_padded, AES.block_size)

    return decrypted.decode('utf-8')