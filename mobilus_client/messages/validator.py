from __future__ import annotations

from typing import TYPE_CHECKING

from mobilus_client.messages.status import MessageStatus
from mobilus_client.proto import LoginResponse

if TYPE_CHECKING:
    from mobilus_client.utils.types import MessageRequest, MessageResponse


class MessageValidator:
    @staticmethod
    def validate(message: (MessageRequest | MessageResponse | None)
        ) ->MessageStatus:
        """TODO: Implement this function"""
        if message is None:
            return MessageStatus.ERROR_INVALID_MESSAGE
    
        # Check if it's a MessageRequest or MessageResponse
        if hasattr(message, 'is_valid'):
            if message.is_valid():
                return MessageStatus.SUCCESS
            return MessageStatus.ERROR_INVALID_MESSAGE
    
        # Basic validation for other cases
        if not hasattr(message, '__dict__') or not message.__dict__:
            return MessageStatus.ERROR_INVALID_MESSAGE
    
        return MessageStatus.SUCCESS
