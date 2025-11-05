class SessionState:
    def __init__(self):
        self.user_id = None
        self.current_trip_id = None
        self.current_event_id = None
        self.recent_action = None
        self.memory = []

    def update(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "current_trip_id": self.current_trip_id,
            "current_event_id": self.current_event_id,
            "recent_action": self.recent_action
        }

session = SessionState()