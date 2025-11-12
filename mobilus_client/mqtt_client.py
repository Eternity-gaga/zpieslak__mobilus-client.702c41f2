from __future__ import annotations

import logging
import threading
from typing import Any, cast

import paho.mqtt.client as mqtt

from mobilus_client.messages.encryptor import MessageEncryptor
from mobilus_client.messages.factory import MessageFactory
from mobilus_client.messages.status import MessageStatus
from mobilus_client.messages.validator import MessageValidator
from mobilus_client.proto import LoginRequest, LoginResponse
from mobilus_client.utils.types import MessageRequest

logger = logging.getLogger(__name__)


class MqttClient(mqtt.Client):
    _userdata: dict[str, Any]

    def __init__(self, **kwargs: Any) -> None:
        """Initialize the MQTT client with default callbacks and settings"""
        super().__init__(**kwargs)
        self._userdata = {}
        self.on_connect = self._on_connect_wrapper
        self.on_disconnect = self._on_disconnect_wrapper
        self.on_subscribe = self._on_subscribe_wrapper
        self.on_message = self._on_message_wrapper

    def send_request(self, command: str, **params: (str | bytes | int | None)) -> None:
        """Send a request message with the given command and parameters"""
        request = MessageRequest(command=command, **params)
        encrypted = MessageEncryptor.encrypt(request)
        self.publish(
            topic=f"requests/{command}",
            payload=encrypted,
            qos=1,
            retain=False
        )

    def on_disconnect(self, _client: mqtt.Client, _userdata: dict[str, Any],
                     reason_code: int) -> None:
        """Handle disconnection from the MQTT broker"""
        logger.info(f"Disconnected from MQTT broker with reason code: {reason_code}")
        if reason_code != 0:
            logger.warning("Unexpected disconnection, attempting to reconnect...")
            threading.Thread(target=self.reconnect).start()

    def on_connect(self, client: mqtt.Client, userdata: dict[str, Any],
                  *_args: Any) -> None:
        """Handle successful connection to the MQTT broker"""
        logger.info("Successfully connected to MQTT broker")
        self._userdata = userdata
        self.subscribe("responses/#", qos=1)

    def on_subscribe(self, _client: mqtt.Client, userdata: dict[str, Any],
                     *_args: Any) -> None:
        """Handle successful subscription to a topic"""
        logger.debug(f"Successfully subscribed to topics, userdata: {userdata}")

    def on_message(self, _client: mqtt.Client, userdata: dict[str, Any],
                   mqtt_message: mqtt.MQTTMessage) -> None:
        """Handle incoming MQTT messages"""
        try:
            message = MessageFactory.create(mqtt_message)
            if MessageValidator.validate(message):
                if isinstance(message, LoginResponse):
                    self._handle_login_response(message)
                else:
                    self._handle_generic_message(message)
        except Exception as e:
            logger.error(f"Error processing message: {e}")

    def _on_connect_wrapper(self, *args, **kwargs):
        """Wrapper for on_connect to maintain userdata"""
        self.on_connect(*args, **kwargs)

    def _on_disconnect_wrapper(self, *args, **kwargs):
        """Wrapper for on_disconnect to maintain userdata"""
        self.on_disconnect(*args, **kwargs)

    def _on_subscribe_wrapper(self, *args, **kwargs):
        """Wrapper for on_subscribe to maintain userdata"""
        self.on_subscribe(*args, **kwargs)

    def _on_message_wrapper(self, *args, **kwargs):
        """Wrapper for on_message to maintain userdata"""
        self.on_message(*args, **kwargs)

    def _handle_login_response(self, response: LoginResponse) -> None:
        """Handle login response messages"""
        if response.status == MessageStatus.SUCCESS:
            logger.info("Login successful")
        else:
            logger.error(f"Login failed: {response.message}")

    def _handle_generic_message(self, message: Any) -> None:
        """Handle generic response messages"""
        logger.debug(f"Received message: {message}")
