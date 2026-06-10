class EventBus:
    def __init__(self):
        self._subscribers = {}

    def subscribe(self, event_type: str, callback: callable):
        """Subscribe to an event."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        if callback not in self._subscribers[event_type]:
            self._subscribers[event_type].append(callback)

    def publish(self, event_type: str, **kwargs):
        """Publish an event to all subscribers synchronously."""
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                try:
                    callback(**kwargs)
                except Exception as e:
                    import traceback
                    print(f"[EventBus] Error in handler for '{event_type}': {e}")
                    traceback.print_exc()


# Singleton instance
event_bus = EventBus()
