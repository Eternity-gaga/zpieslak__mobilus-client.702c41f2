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
        """Initialize the App with configuration and required components"""
        self._config = config
        self._message_registry = MessageRegistry()
        self._key_registry = KeyRegistry()
        self._mqtt_client = MqttClient(
            host=config.mqtt_host,
            port=config.mqtt_port,
            client_id=socket.gethostname(),
            message_registry=self._message_registry,
            key_registry=self._key_registry
        )
        self._serializer = MessageSerializer(
            message_registry=self._message_registry,
            key_registry=self._key_registry
        )

    def call(self, commands: list[tuple[str, dict[str, str]]]) -> str:
        """Process a list of commands and return a response"""
        if not commands:
            return self._empty_response()
            
        responses = []
        for command, params in commands:
            try:
                # Process each command here
                # In a real implementation, this would handle specific commands
                response = f"Processed {command} with params {params}"
                responses.append(response)
            except Exception as e:
                logger.error(f"Error processing command {command}: {str(e)}")
                responses.append(f"Error: {str(e)}")
                
        return "\n".join(responses) if responses else self._empty_response()

    def _empty_response(self) -> str:
        """Return a standardized empty response"""
        return "No response"
