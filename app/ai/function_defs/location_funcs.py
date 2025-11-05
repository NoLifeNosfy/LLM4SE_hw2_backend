FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "create_location",
            "description": "Create a new location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location_create": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "address": {"type": "string"},
                            "lng": {"type": "number"},
                            "lat": {"type": "number"},
                            "place_id": {"type": "string"},
                            "type": {"type": "string"},
                            "metadata": {"type": "object"}
                        },
                        "required": ["name"]
                    }
                },
                "required": ["location_create"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_location_by_id",
            "description": "Get a single location by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "location_id": {
                        "type": "string",
                        "description": "The ID of the location"
                    }
                },
                "required": ["location_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_locations_by_name",
            "description": "Search for locations by name",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the location to search for"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_location_by_id",
            "description": "Update an existing location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location_id": {
                        "type": "string",
                        "description": "The ID of the location to update"
                    },
                    "location_update": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "address": {"type": "string"},
                            "lng": {"type": "number"},
                            "lat": {"type": "number"},
                            "place_id": {"type": "string"},
                            "type": {"type": "string"},
                            "metadata": {"type": "object"}
                        },
                        "required": ["name"]
                    }
                },
                "required": ["location_id", "location_update"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "upsert_location",
            "description": "Create a new location or update an existing one if it matches by name and address",
            "parameters": {
                "type": "object",
                "properties": {
                    "location_create": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "address": {"type": "string"},
                            "lng": {"type": "number"},
                            "lat": {"type": "number"},
                            "place_id": {"type": "string"},
                            "type": {"type": "string"},
                            "metadata": {"type": "object"}
                        },
                        "required": ["name"]
                    }
                },
                "required": ["location_create"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_location_by_id",
            "description": "Delete a location by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "location_id": {
                        "type": "string",
                        "description": "The ID of the location to delete"
                    }
                },
                "required": ["location_id"]
            }
        }
    }
]
