
-- Enable the pgcrypto extension to generate UUIDs if not already enabled.
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create a function to automatically update the 'updated_at' timestamp.
CREATE OR REPLACE FUNCTION trigger_set_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS "users";
CREATE TABLE "users" (
  "id" UUID PRIMARY KEY,
  "email" VARCHAR(255) UNIQUE NOT NULL,
  "preferences" JSONB,
  "created_at" TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE "users" OWNER TO postgres;
COMMENT ON TABLE "users" IS 'Stores user account information and personal preferences.';
COMMENT ON COLUMN "users"."id" IS 'Unique identifier for the user, from Supabase Auth.';

-- ----------------------------
-- Table structure for trips
-- ----------------------------
DROP TABLE IF EXISTS "trips";
CREATE TABLE "trips" (
  "id" UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  "user_id" UUID NOT NULL REFERENCES "users"("id") ON DELETE CASCADE,
  "name" VARCHAR(255) NOT NULL,
  "destination" VARCHAR(255) NOT NULL,
  "start_date" DATE,
  "end_date" DATE,
  "total_budget" DECIMAL(12, 2),
  "currency" VARCHAR(3),
  "notes" TEXT,
  "created_at" TIMESTAMPTZ NOT NULL DEFAULT now(),
  "updated_at" TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE "trips" OWNER TO postgres;
COMMENT ON TABLE "trips" IS 'Stores the main details for each travel itinerary.';

-- Create a trigger on the trips table to auto-update the updated_at column
CREATE TRIGGER set_timestamp
BEFORE UPDATE ON "trips"
FOR EACH ROW
EXECUTE PROCEDURE trigger_set_timestamp();

-- ----------------------------
-- Table structure for days
-- ----------------------------
DROP TABLE IF EXISTS "days";
CREATE TABLE "days" (
  "id" UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  "trip_id" UUID NOT NULL REFERENCES "trips"("id") ON DELETE CASCADE,
  "day_number" INTEGER NOT NULL,
  "date" DATE NOT NULL,
  "theme" VARCHAR(255)
);

ALTER TABLE "days" OWNER TO postgres;
COMMENT ON TABLE "days" IS 'Breaks down a trip into individual days.';

-- ----------------------------
-- Table structure for events
-- ----------------------------
DROP TABLE IF EXISTS "events";
CREATE TABLE "events" (
  "id" UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  "day_id" UUID NOT NULL REFERENCES "days"("id") ON DELETE CASCADE,
  "start_time" TIME,
  "end_time" TIME,
  "description" TEXT NOT NULL,
  "type" VARCHAR(50) NOT NULL,
  "budgeted_amount" DECIMAL(10, 2),
  "details" JSONB
);

ALTER TABLE "events" OWNER TO postgres;
COMMENT ON TABLE "events" IS 'Stores the details of each event or activity within a day.';
COMMENT ON COLUMN "events"."details" IS 'Stores type-specific attributes, e.g., origin/destination for transport.';

-- ----------------------------
-- Table structure for expenses
-- ----------------------------
DROP TABLE IF EXISTS "expenses";
CREATE TABLE "expenses" (
  "id" UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  "trip_id" UUID NOT NULL REFERENCES "trips"("id") ON DELETE CASCADE,
  "day_id" UUID REFERENCES "days"("id") ON DELETE SET NULL,
  "event_id" UUID REFERENCES "events"("id") ON DELETE SET NULL,
  "amount" DECIMAL(10, 2) NOT NULL,
  "category" VARCHAR(50) NOT NULL,
  "description" TEXT,
  "expense_date" DATE NOT NULL,
  "created_at" TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE "expenses" OWNER TO postgres;
COMMENT ON TABLE "expenses" IS 'Stores individual expense records. Can be linked to a trip, a day, or a specific event.';

