from __future__ import annotations

from typing import TYPE_CHECKING

from mobilus_client.proto import CallEventsRequest, LoginResponse

if TYPE_CHECKING:
    from mobilus_client.utils.types import MessageRequest, MessageResponse


class KeyRegistry:

    def __init__(self, user_key: bytes) -> None:
        """Initialize the key registry with a user's base key"""
        self.user_key = user_key
        self._keys: dict[str, bytes] = {}

    def get_keys(self) -> dict[str, bytes]:
        """Return all registered keys"""
        return self._keys.copy()

    def register_keys(self, message: LoginResponse) -> None:
        """Register new keys from a LoginResponse message"""
        # Assuming LoginResponse contains a dictionary of keys
        if hasattr(message, 'keys'):
            self._keys.update(message.keys)

    def get_decryption_key(self, message_klass: type[MessageResponse]) -> bytes:
        """Get the decryption key for a specific message response type"""
        # Use the class name as the key identifier
        key_name = f"{message_klass.__name__}_decrypt"
        return self._keys.get(key_name, self.user_key)

    def get_encryption_key(self, message_klass: type[MessageRequest]) -> (bytes | None):
        """Get the encryption key for a specific message request type"""
        # Use the class name as the key identifier
        key_name = f"{message_klass.__name__}_encrypt"
        return self._keys.get(key_name, None)
