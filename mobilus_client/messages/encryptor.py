from __future__ import annotations

import struct
import time
from typing import TYPE_CHECKING, ClassVar, cast

from google.protobuf.message import DecodeError

from mobilus_client.proto import (
    CallEventsRequest,
    CurrentStateRequest,
    CurrentStateResponse,
    DevicesListRequest,
    DevicesListResponse,
    LoginRequest,
    LoginResponse,
)
from mobilus_client.utils.encryption import create_iv, decrypt_body, encrypt_body
from mobilus_client.utils.types import MessageRequest, MessageResponse

if TYPE_CHECKING:
    from mobilus_client.registries.key import KeyRegistry


class MessageEncryptor:
    CATEGORY_MAP: ClassVar[dict[int, type[MessageRequest | MessageResponse]]] = {
        1: LoginRequest,
        2: LoginResponse,
        3: DevicesListRequest,
        4: DevicesListResponse,
        13: CallEventsRequest,
        26: CurrentStateRequest,
        27: CurrentStateResponse,
    }
    CLASS_TO_CATEGORY_MAP: ClassVar[dict[type[MessageRequest | MessageResponse], int]] = {
        v: k for k, v in CATEGORY_MAP.items()
    }

    @staticmethod
    def encrypt(message: MessageRequest, client_id: str, key_registry: KeyRegistry) -> bytes:
        category = MessageEncryptor.CLASS_TO_CATEGORY_MAP.get(type(message))
        body = message.SerializeToString()
        timestamp = int(time.time())
        length = 17

        private_key = key_registry.get_encryption_key(type(message))

        if private_key is None:
            encrypted_body = body
        else:
            iv = create_iv(timestamp)
            encrypted_body = encrypt_body(private_key, iv, body)

        return (
            struct.pack(">IBI", length, category, timestamp) +
            bytes.fromhex(client_id) +
            struct.pack(">2B", 4, 0) +
            encrypted_body
        )

    @staticmethod
    def decrypt(encrypted_message: bytes, key_registry: KeyRegistry) ->(
        MessageResponse | None):
        """TODO: Implement this function"""
        try:
            # Unpack header (length, category, timestamp)
            header = encrypted_message[:9]
            length, category, timestamp = struct.unpack(">IBI", header)
        
            # Extract client ID (16 bytes) and flags (2 bytes)
            client_id = encrypted_message[9:25]
            flags = encrypted_message[25:27]
        
            # Get the encrypted body
            encrypted_body = encrypted_message[27:]
        
            # Get message class from category
            message_class = MessageEncryptor.CATEGORY_MAP.get(category)
            if message_class is None:
                return None
            
            # Get decryption key
            private_key = key_registry.get_encryption_key(message_class)
        
            if private_key is None:
                # No encryption, parse directly
                body = encrypted_body
            else:
                # Decrypt using timestamp as IV
                iv = create_iv(timestamp)
                body = decrypt_body(private_key, iv, encrypted_body)
        
            # Parse protobuf message
            message = message_class()
            message.ParseFromString(body)
            return message
        
        except (struct.error, DecodeError, ValueError):
            return None
