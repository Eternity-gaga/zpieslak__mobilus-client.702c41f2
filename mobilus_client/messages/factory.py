from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from mobilus_client.proto import (
    CallEvent,
    CallEventsRequest,
    CurrentStateRequest,
    DevicesListRequest,
    LoginRequest,
)

if TYPE_CHECKING:
    from mobilus_client.utils.types import MessageRequest


class CallEventsMessageBuilder:

    def build(self, device_id: str='', value: str='', event_number: str='6'
        ) ->(CallEventsRequest | None):
        """TODO: Implement this function"""
        request = CallEventsRequest()
        if device_id:
            request.device_id = device_id
        if value:
            request.value = value
        if event_number:
            request.event_number = event_number
        return request


class CurrentStateMessageBuilder:
    def build(self) -> CurrentStateRequest:
        return CurrentStateRequest()


class DevicesListMessageBuilder:

    def build(self) ->DevicesListRequest:
        """TODO: Implement this function"""
        return DevicesListRequest()


class LoginMessageBuilder:
    def build(self, login: str = "", password: bytes = b"") -> LoginRequest | None:
        if not login or not password:
            return None

        request = LoginRequest()
        request.login = login
        request.password = password
        return request


class MessageFactory:
    _builders: ClassVar[
      dict[str, LoginMessageBuilder | DevicesListMessageBuilder | CurrentStateMessageBuilder | CallEventsMessageBuilder]
     ] = {
        "call_events": CallEventsMessageBuilder(),
        "current_state": CurrentStateMessageBuilder(),
        "devices_list": DevicesListMessageBuilder(),
        "login": LoginMessageBuilder(),
    }

    @staticmethod
    def create_message(message_name: str, **kwargs: Any) -> MessageRequest | None: # noqa: ANN401
        builder = MessageFactory._builders.get(message_name)
        return builder.build(**kwargs) if builder else None
