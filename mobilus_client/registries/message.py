from collections import Counter
from typing import ClassVar

from mobilus_client.proto import (
    CallEventsRequest,
    CurrentStateRequest,
    CurrentStateResponse,
    DevicesListRequest,
    DevicesListResponse,
    LoginRequest,
    LoginResponse,
)
from mobilus_client.utils.types import MessageRequest, MessageResponse


class MessageRegistry:
    MESSAGE_MAP: ClassVar[dict[type[MessageRequest], type[MessageResponse]]
        ] = {CallEventsRequest: CallEventsRequest, CurrentStateRequest:
        CurrentStateResponse, DevicesListRequest: DevicesListResponse,
        LoginRequest: LoginResponse}

    def __init__(self) -> None:
        """Initialize the registry with empty request and response lists"""
        self._requests: list[MessageRequest] = []
        self._responses: list[MessageResponse] = []

    def register_request(self, message_request: MessageRequest) -> None:
        """Register a new request message"""
        self._requests.append(message_request)

    def register_response(self, message_response: MessageResponse) -> None:
        """Register a new response message"""
        self._responses.append(message_response)

    def get_requests(self) -> list[MessageRequest]:
        """Get all registered requests"""
        return self._requests.copy()

    def get_responses(self) -> list[MessageResponse]:
        """Get all registered responses"""
        return self._responses.copy()

    def all_responses_received(self) -> bool:
        """Check if all requests have corresponding responses"""
        # Count request types and response types
        request_types = Counter(type(req) for req in self._requests)
        response_types = Counter(type(resp) for resp in self._responses)
        
        # Check if we have at least as many responses as requests for each type
        for req_type, req_count in request_types.items():
            resp_type = self.MESSAGE_MAP.get(req_type)
            if resp_type is None:
                return False
            if response_types.get(resp_type, 0) < req_count:
                return False
        return True
