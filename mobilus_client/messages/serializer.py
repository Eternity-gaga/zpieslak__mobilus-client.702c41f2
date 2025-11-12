import json

from google.protobuf.json_format import MessageToJson

from mobilus_client.utils.types import MessageResponse


class MessageSerializer:

    @staticmethod
    def serialize_to_json(message: MessageResponse) -> str:
        """TODO: Implement this function"""
        return MessageToJson(message)

    @staticmethod
    def serialize_list_to_json(messages: list[MessageResponse]) -> str:
        """TODO: Implement this function"""
        return json.dumps([json.loads(MessageToJson(message)) for message in messages])
