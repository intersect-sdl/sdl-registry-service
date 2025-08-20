"""
Registry service configuration schema using Pydantic models.
Harmonized with workspace-service, storage-service, and catalog-service patterns.
"""


from intersect_sdk import HierarchyConfig as SDKHierarchyConfig
from intersect_sdk import IntersectServiceConfig
from pydantic import BaseModel, Field


class HierarchyConfig(BaseModel):
    """INTERSECT hierarchy configuration."""

    organization: str = Field(default="ornl")
    facility: str = Field(default="acl")
    system: str = Field(default="dms")
    subsystem: str | None = Field(default="registry-system")
    service: str = Field(default="registry-service")


class BrokerConfig(BaseModel):
    """Message broker configuration."""

    host: str = Field(default="localhost")
    username: str = Field(default="intersect_username")
    password: str = Field(default="intersect_password")
    port: int = Field(default=1833)
    protocol: str = Field(default="mqtt3.1.1")


class RegistryConfig(BaseModel):
    """Registry-specific configuration."""

    enable_discovery: bool = Field(default=True, description="Enable service discovery")
    heartbeat_interval: int = Field(
        default=30, description="Heartbeat interval in seconds"
    )
    registry_ttl: int = Field(default=300, description="Registry entry TTL in seconds")


class AppConfig(BaseModel):
    """Main application configuration."""

    debug: bool = Field(default=False)
    log_level: str = Field(default="info")
    hierarchy: HierarchyConfig = Field(default_factory=HierarchyConfig)
    brokers: list[BrokerConfig] = Field(default_factory=lambda: [BrokerConfig()])
    registry: RegistryConfig = Field(default_factory=RegistryConfig)

    def to_intersect_config(self) -> IntersectServiceConfig:
        """Convert to INTERSECT SDK configuration format."""
        # Convert hierarchy config
        hierarchy_dict = self.hierarchy.model_dump()
        sdk_hierarchy = SDKHierarchyConfig(**hierarchy_dict)

        # Convert brokers to the format expected by IntersectServiceConfig
        brokers_list = []
        for broker in self.brokers:
            broker_dict = broker.model_dump()
            brokers_list.append(broker_dict)

        # Build config dict to pass to IntersectServiceConfig
        config_dict = {
            "hierarchy": sdk_hierarchy,
            "brokers": brokers_list,
        }

        return IntersectServiceConfig(**config_dict)
