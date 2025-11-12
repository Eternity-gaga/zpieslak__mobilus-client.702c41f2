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
    MESSAGE_MAP: ClassVar[dict[type[MessageRequest], type[MessageResponse]]] = {
        CallEventsRequest: CallEventsRequest,
        CurrentStateRequest: CurrentStateResponse,
        DevicesListRequest: DevicesListResponse,
        LoginRequest: LoginResponse,
    }

    def __init__(self) -> None:
        self._requests: list[MessageRequest] = []
        self._responses: list[MessageResponse] = []

    def register_request(self, message_request: MessageRequest) ->None:
        """TODO: Implement this function"""
        self._requests.append(message_request)

    def register_response(self, message_response: MessageResponse) -> None:
        if message_response is not None and len(str(message_response)) > 0:
            self._responses.append(message_response)

    def get_requests(self) -> list[MessageRequest]:
        return self._requests

    def get_responses(self) -> list[MessageResponse]:
        return self._responses

    def all_responses_received(self) -> bool:
        """Check if all registered requests have received their corresponding responses."""
        request_counts = Counter(type(req) for req in self._requests)
        response_counts = Counter(type(resp) for resp in self._responses)
    
        for req_type, req_count in request_counts.items():
            resp_type = self.MESSAGE_MAP.get(req_type)
            if resp_type is None or response_counts.get(resp_type, 0) < req_count:
                return False
        return True
