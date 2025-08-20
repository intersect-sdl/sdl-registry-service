# Registry Service

The Registry Service manages service registration and discovery in the INTERSECT SDL Backend. It provides capabilities for service registration, heartbeat monitoring, and discovery using MQTT-based messaging.

## Architecture

The Registry Service follows a structured architecture harmonized with other INTERSECT SDL services:

### Configuration Management
- **`config/schema.py`**: Pydantic models for type-safe configuration
- **`config/loader.py`**: Configuration loading from YAML files and environment variables
- **`config.yaml`**: Default configuration file

### Application Structure
- **`main.py`**: FastAPI application setup with lifespan management
- **`routers/`**: API endpoint routing (service, entity)
- **`intersect/`**: INTERSECT SDK capability implementations
- **Legacy file**: `registry-service.py` (deprecated, replaced by `main.py`)

## Configuration

The service supports configuration through both YAML files and environment variables.

### Configuration File

Create a `config.yaml` file (see example in the project root):

```yaml
debug: false
log_level: info
hierarchy:
  organization: "ornl"
  facility: "acl"  
  system: "dms"
  subsystem: "registry-system"
  service: "registry-service"
brokers:
  - host: "localhost"
    port: 1833
    protocol: "mqtt3.1.1"
```

### Environment Variables

Override configuration using environment variables:

#### Debug and Logging
- `DEBUG`: Enable debug mode (true/false)
- `LOG_LEVEL`: Logging level (debug, info, warning, error)

#### INTERSECT Hierarchy
- `INTERSECT_ORGANIZATION`: Organization name
- `INTERSECT_FACILITY`: Facility name  
- `INTERSECT_SYSTEM`: System name
- `INTERSECT_SUBSYSTEM`: Subsystem name
- `INTERSECT_SERVICE`: Service name

#### Message Broker
- `BROKER_HOST`: Broker hostname
- `BROKER_PORT`: Broker port
- `BROKER_USERNAME`: Broker username
- `BROKER_PASSWORD`: Broker password
- `BROKER_PROTOCOL`: Broker protocol (mqtt3.1.1, amqp0.9.1)

#### Registry Settings
- `REGISTRY_ENABLE_DISCOVERY`: Enable service discovery (true/false)
- `REGISTRY_HEARTBEAT_INTERVAL`: Heartbeat interval in seconds
- `REGISTRY_TTL`: Registry entry TTL in seconds

## Features

- **Service Registration**: Register services with metadata and capabilities
- **Service Discovery**: Discover available services by type or capability
- **Heartbeat Monitoring**: Monitor service health with configurable intervals
- **MQTT Integration**: Real-time messaging for service updates
- **Type Safety**: Pydantic-based configuration validation
- **Environment Support**: Flexible configuration via files or environment variables
- **INTERSECT Integration**: Native INTERSECT SDK compatibility

## API Endpoints

### Service Management
- **GET /services**: List registered services
- **POST /services**: Register a new service
- **GET /services/{id}**: Get service details
- **DELETE /services/{id}**: Unregister a service

### Entity Management
- **GET /entities**: List entities
- **POST /entities**: Register new entity
- **GET /entities/{id}**: Get entity details

### Discovery
- **GET /discover**: Discover services by criteria
- **GET /health**: Service health check

## Development

### Running the Service

```bash
# Using uvicorn
uvicorn src.main:app --reload --port 8000

# Or using the configured environment
python -m uvicorn src.main:app --reload
```

### Configuration Loading

The service loads configuration in this order:
1. Default values from Pydantic models
2. Values from `config.yaml` (if present)
3. Environment variable overrides

### Service Registration

Services can register with the registry by providing:
- Service metadata (name, version, description)
- Capability declarations
- Endpoint information
- Health check endpoints

## Migration from Legacy

This service has been harmonized from partially structured patterns to full standardization:

### Key Changes
- ✅ **Schema Harmonization**: Fixed typo ("Hierachy" → "HierarchyConfig"), standardized field names
- ✅ **Configuration Enhancement**: Added comprehensive environment variable support
- ✅ **Field Standardization**: Changed `user_name` to `username`, added missing `host` field
- ✅ **INTERSECT Integration**: Added `to_intersect_config()` method for SDK compatibility
- ✅ **Registry Configuration**: Added registry-specific settings (discovery, heartbeat, TTL)
- ✅ **Unified Structure**: Consistent with workspace-service, storage-service, and catalog-service patterns
- ✅ **Documentation**: Comprehensive configuration and API documentation

### Legacy Files (Replaced)
- `registry-service.py`: Replaced by `main.py` with harmonized configuration usage

### Configuration Migration
- Old `hierachy` → New `hierarchy` (fixed typo)
- Old `user_name` → New `username` (standardized)
- Added missing `host` field in broker configuration
- Enhanced environment variable support

### Backward Compatibility
The service maintains the same API endpoints and functionality while providing improved configuration management and consistency with other INTERSECT SDL services.