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
        """Validate a message and return its status.
        
        Args:
            message: The message to validate, can be MessageRequest, 
                    MessageResponse, or None
            
        Returns:
            MessageStatus: VALID if message is valid, INVALID otherwise
        """
        if message is None:
            return MessageStatus.INVALID
        
        # Check if it's either MessageRequest or MessageResponse
        if isinstance(message, (MessageRequest, MessageResponse)):
            return MessageStatus.VALID
            
        return MessageStatus.INVALID
