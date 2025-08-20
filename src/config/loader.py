"""
Configuration loader for registry service.
Supports loading from YAML files and environment variables.
Harmonized with other INTERSECT SDL services.
"""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from loguru import logger
from pydantic import ValidationError

from .schema import AppConfig


def load_yaml_config(config_path: str | Path) -> dict[str, Any]:
    """Load configuration from a YAML file."""
    try:
        with open(config_path) as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        logger.warning(f"Config file {config_path} not found")
        return {}
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML config file {config_path}: {e}")
        return {}


def load_config() -> AppConfig:
    """Load application configuration from file and environment variables."""
    # Load from .env if it exists
    load_dotenv()

    config_path = os.getenv("CONFIG_FILE", "config.yaml")

    # Try to load from file first
    if os.path.exists(config_path):
        logger.info(f"Loading config from {config_path}")
        file_config = load_yaml_config(config_path)
    else:
        logger.info("No config file found, using defaults and environment variables")
        file_config = {}

    # Environment variable overrides
    env_config: dict[str, Any] = {}

    # Debug mode and logging
    if debug := os.getenv("DEBUG"):
        env_config["debug"] = debug.lower() in ("true", "1", "yes")
    if log_level := os.getenv("LOG_LEVEL"):
        env_config["log_level"] = log_level

    # Hierarchy configuration
    hierarchy_config = {}
    if org := os.getenv("INTERSECT_ORGANIZATION"):
        hierarchy_config["organization"] = org
    if facility := os.getenv("INTERSECT_FACILITY"):
        hierarchy_config["facility"] = facility
    if system := os.getenv("INTERSECT_SYSTEM"):
        hierarchy_config["system"] = system
    if subsystem := os.getenv("INTERSECT_SUBSYSTEM"):
        hierarchy_config["subsystem"] = subsystem
    if service := os.getenv("INTERSECT_SERVICE"):
        hierarchy_config["service"] = service

    if hierarchy_config:
        env_config["hierarchy"] = hierarchy_config

    # Broker configuration
    broker_config = {}
    if broker_host := os.getenv("BROKER_HOST"):
        broker_config["host"] = broker_host
    if broker_username := os.getenv("BROKER_USERNAME"):
        broker_config["username"] = broker_username
    if broker_password := os.getenv("BROKER_PASSWORD"):
        broker_config["password"] = broker_password
    if broker_port := os.getenv("BROKER_PORT"):
        broker_config["port"] = int(broker_port)
    if broker_protocol := os.getenv("BROKER_PROTOCOL"):
        broker_config["protocol"] = broker_protocol

    if broker_config:
        env_config["brokers"] = [broker_config]

    # Registry configuration
    registry_config = {}
    if enable_discovery := os.getenv("REGISTRY_ENABLE_DISCOVERY"):
        registry_config["enable_discovery"] = enable_discovery.lower() in (
            "true",
            "1",
            "yes",
        )
    if heartbeat_interval := os.getenv("REGISTRY_HEARTBEAT_INTERVAL"):
        registry_config["heartbeat_interval"] = int(heartbeat_interval)
    if registry_ttl := os.getenv("REGISTRY_TTL"):
        registry_config["registry_ttl"] = int(registry_ttl)

    if registry_config:
        env_config["registry"] = registry_config

    # Merge configurations: file config + env overrides
    merged_config: dict[str, Any] = {**file_config, **env_config}

    try:
        return AppConfig.model_validate(merged_config)
    except ValidationError as e:
        logger.error(f"Configuration validation error: {e}")
        raise
