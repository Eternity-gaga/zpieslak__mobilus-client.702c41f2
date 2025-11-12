from hashlib import sha256
from struct import pack

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def create_iv(value: int) ->bytearray:
    """TODO: Implement this function"""
    packed_value = pack('!I', value)  # pack as 4-byte unsigned integer (big-endian)
    hashed = sha256(packed_value).digest()  # get 32-byte hash
    return bytearray(hashed[:16])  # return first 16 bytes as bytearray


def create_key(value: str) -> bytes:
    return sha256(value.encode("utf-8")).digest()


def decrypt_body(key: bytes, iv: bytes, value: bytes) -> bytes:
    decryptor = Cipher(algorithms.AES(key), modes.CFB(iv)).decryptor()
    return decryptor.update(value) + decryptor.finalize()


def encrypt_body(key: bytes, iv: bytes, value: bytes) -> bytes:
    encryptor = Cipher(algorithms.AES(key), modes.CFB(iv)).encryptor()
    return encryptor.update(value) + encryptor.finalize()
