# Database Design - AI Travel Planner

**Version:** 1.0
**Author:** Gemini
**Date:** 2025-10-18

---

## 1. Introduction

This document outlines the database schema for the AI Travel Planner backend. The design is based on a relational model, suitable for implementation in a PostgreSQL database like the one provided by Supabase. The schema is designed to be normalized and scalable, supporting all the features outlined in the requirement analysis.

## 2. Schema Diagram (Conceptual)

```
+-------------+      +-------------+      +----------+      +----------+
|   users     |      |    trips    |      |   days   |      |  events  |
|-------------|      |-------------|      |----------|      |----------|
| id (PK)     |----<| user_id (FK)|      | id (PK)  |      | id (PK)  |
| email       |      | id (PK)     |----<| trip_id(FK)|----<| day_id(FK)|
| preferences |      | name        |      | day_number |      | start_time|
| ...         |      | destination |      | date     |      | end_time  |
+-------------+      | ...         |      | theme    |      | ...       |
                     +-------------+      +----------+      +----------+
                            |
                            |
              +-------------+-------------+
              |                           |
      +-------------+             +--------------+
      |   budgets   |             |   expenses   |
      |-------------|             |--------------|
      | id (PK)     |             | id (PK)      |
      | trip_id(FK) |             | trip_id (FK) |
      | total_amount|             | amount       |
      | currency    |             | category     |
      | ...         |             | ...          |
      +-------------+             +--------------+

```

## 3. Table Definitions

### 3.1. `users` Table

Stores user account information and personal preferences.

| Column Name   | Data Type     | Constraints                   | Description                                                  |
|---------------|---------------|-------------------------------|--------------------------------------------------------------|
| `id`          | `UUID`        | Primary Key                   | Unique identifier for the user, from Supabase Auth.          |
| `email`       | `VARCHAR(255)`| Unique, Not Null              | User's email address for login.                              |
| `preferences` | `JSONB`       | Nullable                      | Stores user preferences like preferred cities, travel style. |
| `created_at`  | `TIMESTAMPTZ` | Not Null, Default: `now()`    | Timestamp of when the user account was created.              |

**Example `preferences` JSON:**
```json
{
  "last_selected_city": "Tokyo",
  "preferred_cities": ["Kyoto", "Osaka"],
  "travel_style": "budget-conscious",
  "dietary_restrictions": ["vegetarian"]
}
```

### 3.2. `trips` Table

Stores the main details for each travel itinerary.

| Column Name     | Data Type      | Constraints                   | Description                                                  |
|-----------------|----------------|-------------------------------|--------------------------------------------------------------|
| `id`            | `UUID`         | Primary Key, Default: `gen_random_uuid()` | Unique identifier for the trip.                   |
| `user_id`       | `UUID`         | Foreign Key to `users.id`     | Links the trip to a user.                                    |
| `name`          | `VARCHAR(255)` | Not Null                      | User-defined name for the trip (e.g., "Japan Winter Trip").  |
| `destination`   | `VARCHAR(255)` | Not Null                      | The primary destination of the trip.                         |
| `start_date`    | `DATE`         | Nullable                      | The starting date of the trip.                               |
| `end_date`      | `DATE`         | Nullable                      | The ending date of the trip.                                 |
| `total_budget`  | `DECIMAL(12, 2)`| Nullable                      | The overall estimated or target budget for the entire trip.  |
| `currency`      | `VARCHAR(3)`   | Nullable                      | The currency for the trip's budget (e.g., 'CNY', 'USD').     |
| `notes`         | `TEXT`         | Nullable                      | General notes or comments about the trip.                    |
| `created_at`    | `TIMESTAMPTZ`  | Not Null, Default: `now()`    | Timestamp of when the trip was created.                      |
| `updated_at`    | `TIMESTAMPTZ`  | Not Null, Default: `now()`    | Timestamp of the last update.                                |

### 3.3. `days` Table

Breaks down a trip into individual days.

| Column Name  | Data Type | Constraints                               | Description                               |
|--------------|-----------|-------------------------------------------|-------------------------------------------|
| `id`         | `UUID`    | Primary Key, Default: `gen_random_uuid()` | Unique identifier for the day entry.      |
| `trip_id`    | `UUID`    | Foreign Key to `trips.id`, On Delete Cascade | Links the day to a specific trip.         |
| `day_number` | `INTEGER` | Not Null                                  | The sequence number of the day in the trip (1, 2, 3...). |
| `date`       | `DATE`    | Not Null                                  | The specific date for this day's plan.    |
| `theme`      | `VARCHAR(255)`| Nullable                                | A theme for the day (e.g., "Cultural Exploration"). |

### 3.4. `events` Table

Stores the details of each event or activity within a day.

| Column Name      | Data Type        | Constraints                               | Description                                                  |
|------------------|------------------|-------------------------------------------|--------------------------------------------------------------|
| `id`             | `UUID`           | Primary Key, Default: `gen_random_uuid()` | Unique identifier for the event.                             |
| `day_id`         | `UUID`           | Foreign Key to `days.id`, On Delete Cascade | Links the event to a specific day.                          |
| `start_time`     | `TIME`           | Nullable                                  | The scheduled start time of the event.                       |
| `end_time`       | `TIME`           | Nullable                                  | The scheduled end time of the event.                         |
| `description`    | `TEXT`           | Not Null                                  | Detailed description of the event.                           |
| `type`           | `VARCHAR(50)`    | Not Null                                  | Category of the event (e.g., `DINING`, `ATTRACTION`, `TRANSPORT`). |
| `budgeted_amount`| `DECIMAL(10, 2)` | Nullable                                  | The budgeted amount for this specific event.                 |
| `details`        | `JSONB`          | Nullable                                  | Stores type-specific attributes for the event.               |

**Example `details` JSON for a `TRANSPORT` event:**
```json
{
  "origin": {
    "name": "Tokyo Station",
    "address": "1 Chome Marunouchi, Chiyoda City, Tokyo"
  },
  "destination": {
    "name": "Kyoto Station",
    "address": "Higashishiokoji Kamadonocho, Shimogyo Ward, Kyoto"
  },
  "mode": "Shinkansen",
  "confirmation_number": "ABC12345"
}
```

### 3.5. `expenses` Table

Stores individual expense records. An expense can be linked to a trip, a day, or a specific event.

| Column Name    | Data Type      | Constraints                               | Description                                                  |
|----------------|----------------|-------------------------------------------|--------------------------------------------------------------|
| `id`           | `UUID`         | Primary Key, Default: `gen_random_uuid()` | Unique identifier for the expense.                           |
| `trip_id`      | `UUID`         | Foreign Key to `trips.id`, On Delete Cascade | Links the expense to the overall trip.                      |
| `day_id`       | `UUID`         | Foreign Key to `days.id`, Nullable, On Delete Cascade | Links the expense to a specific day (for daily totals).    |
| `event_id`     | `UUID`         | Foreign Key to `events.id`, Nullable, On Delete Cascade | Links the expense to a specific event.                     |
| `amount`       | `DECIMAL(10, 2)`| Not Null                                  | The amount of the expense.                                   |
| `category`     | `VARCHAR(50)`  | Not Null                                  | Category of the expense (e.g., `FOOD`, `TRANSPORT`, `SHOPPING`). |
| `description`  | `TEXT`         | Nullable                                  | A brief description of the expense.                          |
| `expense_date` | `DATE`         | Not Null                                  | The date the expense was incurred.                           |
| `created_at`   | `TIMESTAMPTZ`  | Not Null, Default: `now()`                | Timestamp of when the expense was recorded.                  |

