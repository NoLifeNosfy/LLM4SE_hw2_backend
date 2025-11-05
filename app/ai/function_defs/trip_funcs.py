from app.services.trip_service import get_trips_by_userid, get_trip_by_id, create_trip, update_trip_by_id, delete_trip_by_id

FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_trips_by_userid",
            "description": "Get all trips for the current user",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_trip_by_id",
            "description": "Get a single trip by its ID",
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
            "name": "create_trip",
            "description": "Create a new trip",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_create": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "start_date": {"type": "string", "format": "date"},
                            "end_date": {"type": "string", "format": "date"},
                            "total_budget": {"type": "number"},
                            "currency": {"type": "string"},
                            "metadata": {"type": "object"}
                        },
                        "required": ["title"]
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_create", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_trip_by_id",
            "description": "Update an existing trip",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip to update"
                    },
                    "trip_update": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "start_date": {"type": "string", "format": "date"},
                            "end_date": {"type": "string", "format": "date"},
                            "total_budget": {"type": "number"},
                            "currency": {"type": "string"},
                            "metadata": {"type": "object"}
                        }
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "trip_update", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_trip_by_id",
            "description": "Delete a trip by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip to delete"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "user_id"]
            }
        }
    }
]
