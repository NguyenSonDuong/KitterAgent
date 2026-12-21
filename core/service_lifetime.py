from enum import Enum


class ServiceLifetime(str, Enum):
    """Định nghĩa vòng đời (lifetime) của một service được đăng ký trong DI Container."""

    SINGLETON = "singleton"
    TRANSIENT = "transient"
