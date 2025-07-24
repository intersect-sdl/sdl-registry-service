from pydantic import BaseModel, Field
from typing import Optional


class BrokerConfig(BaseModel):
    user_name: str = Field()
    password: str = Field()
    port: int = Field()
    protocol: str = Field()


class HierachyConfig(BaseModel):
    organization: str = Field(default="organization")
    facility: str = Field(default="facility")
    system: Optional[str] = Field(default="system")
    subsystem: Optional[str] = Field(default="subsystem")
    service: Optional[str] = Field(default="service")


class AppConfig(BaseModel):
    debug: bool = Field(default=False)
    log_level: str = Field(default="info")
    hierarchy: HierachyConfig = Field(default_factory=HierachyConfig)
    brokers: list[BrokerConfig]
