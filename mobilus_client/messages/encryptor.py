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
    def encrypt(message: MessageRequest, client_id: str, key_registry: KeyRegistry
        ) ->bytes:
        """TODO: Implement this function"""
        # Get message category
        category = MessageEncryptor.CLASS_TO_CATEGORY_MAP[message.__class__]
    
        # Get current timestamp
        timestamp = int(time.time())
    
        # Get encryption key
        key = key_registry.get_encryption_key(message.__class__)
    
        # Create IV
        iv = create_iv(timestamp)
    
        # Serialize message to bytes
        body = message.SerializeToString()
    
        # Encrypt body
        encrypted_body = encrypt_body(key, iv, body)
    
        # Pack header (platform and response code set to 0 for requests)
        header = struct.pack(
            ">IBI6sBB",
            len(encrypted_body),  # length
            category,             # category
            timestamp,            # timestamp
            client_id.encode(),   # user_id (6 bytes)
            0,                    # platform
            0                     # response code
        )
    
        # Combine header and encrypted body
        return header + encrypted_body

    @staticmethod
    def decrypt(encrypted_message: bytes, key_registry: KeyRegistry) -> MessageResponse | None:
        # Define header format and calculate size
        header_format = ">IBI6sBB"
        header_size = struct.calcsize(header_format)

        # Do early return if message is too short
        if len(encrypted_message) < header_size:
            return None

        # Unpack header
        length, category, timestamp, user_id, platform, response_code = struct.unpack(
            header_format, encrypted_message[:header_size])

        # Extract encrypted body
        encrypted_body = encrypted_message[header_size:]

        # Choose proper klass
        message_klass = MessageEncryptor.CATEGORY_MAP.get(category)

        if message_klass is None:
            return None

        message_klass = cast(type[MessageResponse], message_klass)

        # Choose proper decryption key
        key = key_registry.get_decryption_key(message_klass)

        # Decrypt body
        iv = create_iv(timestamp)
        body = decrypt_body(key, iv, encrypted_body)

        try:
            message = message_klass()
            message.ParseFromString(body)
        except DecodeError:
            return None

        return message
