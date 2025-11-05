FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "add_route_to_trip",
            "description": "Add a new route to a trip",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip"
                    },
                    "route": {
                        "type": "object",
                        "properties": {
                            "from_event_id": {"type": "string"},
                            "to_event_id": {"type": "string"},
                            "mode": {"type": "string"},
                            "distance": {"type": "integer"},
                            "duration": {"type": "integer"},
                            "budget": {"type": "number"},
                            "geometry": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "lat": {"type": "number"},
                                        "lng": {"type": "number"}
                                    },
                                    "required": ["lat", "lng"]
                                }
                            },
                            "details": {"type": "string"}
                        },
                        "required": ["from_event_id", "to_event_id", "mode"]
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "route", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_routes_for_trip",
            "description": "Get all routes for a specific trip",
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
            "name": "get_route_by_id",
            "description": "Get a single route by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "route_id": {
                        "type": "string",
                        "description": "The ID of the route"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["route_id", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_route_by_id",
            "description": "Update an existing route",
            "parameters": {
                "type": "object",
                "properties": {
                    "route_id": {
                        "type": "string",
                        "description": "The ID of the route to update"
                    },
                    "route_update": {
                        "type": "object",
                        "properties": {
                            "from_event_id": {"type": "string"},
                            "to_event_id": {"type": "string"},
                            "mode": {"type": "string"},
                            "distance": {"type": "integer"},
                            "duration": {"type": "integer"},
                            "budget": {"type": "number"},
                            "geometry": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "lat": {"type": "number"},
                                        "lng": {"type": "number"}
                                    },
                                    "required": ["lat", "lng"]
                                }
                            },
                            "details": {"type": "string"}
                        }
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["route_id", "route_update", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_route_by_id",
            "description": "Delete a route by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "route_id": {
                        "type": "string",
                        "description": "The ID of the route to delete"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["route_id", "user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_route_from_events",
            "description": "Generate a route between two events",
            "parameters": {
                "type": "object",
                "properties": {
                    "trip_id": {
                        "type": "string",
                        "description": "The ID of the trip"
                    },
                    "start_id": {
                        "type": "string",
                        "description": "The ID of the starting event"
                    },
                    "end_id": {
                        "type": "string",
                        "description": "The ID of the ending event"
                    },
                    "mode": {
                        "type": "string",
                        "description": "The transportation mode"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user"
                    }
                },
                "required": ["trip_id", "start_id", "end_id", "mode", "user_id"]
            }
        }
    }
]
