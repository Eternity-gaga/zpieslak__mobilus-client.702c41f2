import secrets
from dataclasses import dataclass, field

from mobilus_client.utils.encryption import create_key


@dataclass
class Config:
    gateway_host: str
    user_login: str
    user_password: str

    auth_timeout_period: float = 30
    client_id: str = field(default_factory=lambda: secrets.token_hex(6).upper())
    gateway_port: int = 8884
    gateway_protocol: str = "websockets"
    timeout_period: float = 30
    user_key: bytes = b""

    def __post_init__(self) ->None:
        """TODO: Implement this function"""
        if not self.user_key:
            self.user_key = create_key(self.user_password.encode())
    
        if not self.gateway_host:
            raise ValueError("gateway_host cannot be empty")
    
        if not self.user_login:
            raise ValueError("user_login cannot be empty")
    
        if not self.user_password:
            raise ValueError("user_password cannot be empty")
    
        if self.auth_timeout_period <= 0:
            raise ValueError("auth_timeout_period must be positive")
    
        if self.timeout_period <= 0:
            raise ValueError("timeout_period must be positive")
