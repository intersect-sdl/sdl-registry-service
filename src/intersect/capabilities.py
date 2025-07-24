from intersect_sdk import (
    IntersectBaseCapabilityImplementation,
    intersect_status,
    intersect_message,
)


class RegistryServiceCapabilityImplementation(IntersectBaseCapabilityImplementation):
    """Rudimentary capability implementation example.

    All capability implementations are required to have an @intersect_status decorated function,
    but we do not use it here.

    The operation we are calling is `say_hello_to_name` , so the message being sent will need to have
    an operationId of `say_hello_to_name`. The operation expects a string sent to it in the payload,
    and will send a string back in its own payload.
    """

    intersect_sdk_capability_name = "RegistryService"

    @intersect_status()
    def status(self) -> str:
        """Basic status function which returns a hard-coded string."""
        return "Up"

    @intersect_message()
    def get_repositories(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"


class NamedRegistryCapabilityImplementation(IntersectBaseCapabilityImplementation):
    @intersect_status()
    def status(self) -> str:
        """Basic status function which returns a hard-coded string."""
        return "Up"

    @intersect_message()
    def get_registry_items(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"

    @intersect_message()
    def get_registry_item(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"

    @intersect_message()
    def create_registry_item(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"

    @intersect_message()
    def update_registry_item(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"

    @intersect_message()
    def delete_registry_item(self, name: str) -> str:
        """Takes in a string parameter and says 'Hello' to the parameter!"""
        return f"Hello, {name}!"
