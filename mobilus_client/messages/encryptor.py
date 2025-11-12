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
    CATEGORY_MAP: ClassVar[dict[int, type[MessageRequest | MessageResponse]]
        ] = {(1): LoginRequest, (2): LoginResponse, (3): DevicesListRequest,
        (4): DevicesListResponse, (13): CallEventsRequest, (26):
        CurrentStateRequest, (27): CurrentStateResponse}
    CLASS_TO_CATEGORY_MAP: ClassVar[dict[type[MessageRequest |
        MessageResponse], int]] = {v: k for k, v in CATEGORY_MAP.items()}

    @staticmethod
    def encrypt(message: MessageRequest, client_id: str, key_registry:
        KeyRegistry) -> bytes:
        """Encrypt a message for sending to the server."""
        category = MessageEncryptor.CLASS_TO_CATEGORY_MAP[type(message)]
        serialized = message.SerializeToString()
        iv = create_iv()
        encrypted_body = encrypt_body(serialized, key_registry.get_key(client_id), iv)
        
        # Pack format: timestamp (8 bytes), category (4 bytes), iv (16 bytes), encrypted body
        timestamp = int(time.time())
        return struct.pack(
            "!QI16s",
            timestamp,
            category,
            iv
        ) + encrypted_body

    @staticmethod
    def decrypt(encrypted_message: bytes, key_registry: KeyRegistry) -> (
        MessageResponse | None):
        """Decrypt a message received from the server."""
        try:
            # Unpack header: timestamp (8 bytes), category (4 bytes), iv (16 bytes)
            header_size = struct.calcsize("!QI16s")
            if len(encrypted_message) < header_size:
                return None
                
            timestamp, category, iv = struct.unpack("!QI16s", encrypted_message[:header_size])
            encrypted_body = encrypted_message[header_size:]
            
            message_class = MessageEncryptor.CATEGORY_MAP.get(category)
            if message_class is None:
                return None
                
            decrypted_body = decrypt_body(encrypted_body, key_registry.get_server_key(), iv)
            message = message_class()
            message.ParseFromString(decrypted_body)
            return cast(MessageResponse, message)
            
        except (struct.error, DecodeError, ValueError):
            return None
