import logging
import socket

from mobilus_client.config import Config
from mobilus_client.messages.serializer import MessageSerializer
from mobilus_client.mqtt_client import MqttClient
from mobilus_client.registries.key import KeyRegistry
from mobilus_client.registries.message import MessageRegistry

logger = logging.getLogger(__name__)


class App:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.message_registry = MessageRegistry()
        self.key_registry = KeyRegistry(config.user_key)
        self.client = MqttClient(
            client_id=config.client_id,
            transport=config.gateway_protocol,
            userdata={
                "config": config,
                "key_registry": self.key_registry,
                "message_registry": self.message_registry,
            },
        )

    def call(self, commands: list[tuple[str, dict[str, str]]]) ->str:
        """TODO: Implement this function"""
        if not commands:
            return self._empty_response()
    
        messages = []
        for command_name, params in commands:
            try:
                message_type = self.message_registry.get_message_type(command_name)
                message = message_type.from_dict(params)
                messages.append(message)
            except Exception as e:
                logger.error(f"Failed to process command {command_name}: {str(e)}")
                continue
    
        if not messages:
            return self._empty_response()
    
        return MessageSerializer.serialize_list_to_json(messages)

    def _empty_response(self) -> str:
        return MessageSerializer.serialize_list_to_json([])
