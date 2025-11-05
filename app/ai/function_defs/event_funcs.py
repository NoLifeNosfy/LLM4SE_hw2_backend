FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "add_event_to_trip",
            "description": "Add a new event to a trip",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip"
                    },
                    "event": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "start_time": {"type": "string", "format": "time"},
                            "end_time": {"type": "string", "format": "time"},
                            "type": {"type": "string"},
                            "budget": {"type": "number"},
                            "details": {"type": "object"},
                            "day_index": {"type": "integer"},
                            "location_id": {"type": "string"}
                        },
                        "required": ["title", "type", "day_index"]
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "event", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_events_for_trip",
            "description": "Get all events for a specific trip",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_event_by_id",
            "description": "Get a single event by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "The ID of the event"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["event_id", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_event_by_id",
            "description": "Update an existing event",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "The ID of the event to update"
                    },
                    "event_update": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "start_time": {"type": "string", "format": "time"},
                            "end_time": {"type": "string", "format": "time"},
                            "type": {"type": "string"},
                            "budget": {"type": "number"},
                            "details": {"type": "object"},
                            "day_index": {"type": "integer"},
                            "location_id": {"type": "string"}
                        }
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["event_id", "event_update", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_event_by_id",
            "description": "Delete an event by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "The ID of the event to delete"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["event_id", "user_id"]
            }
        }
    }
]