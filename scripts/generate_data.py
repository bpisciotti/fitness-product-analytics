from pathlib import Path
from datetime import datetime, timedelta
import random

import pandas as pd


# Make synthetic data reproducible
random.seed(42)

NUM_USERS = 1_000
START_DATE = datetime(2026, 1, 1)

# Locate the project root regardless of where the script is run
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"

RAW_DATA_FOLDER.mkdir(parents=True, exist_ok=True)


def generate_users() -> pd.DataFrame:
    """Generate synthetic fitness-app users."""

    fitness_levels = ["beginner", "intermediate", "advanced"]
    fitness_weights = [0.60, 0.30, 0.10]

    age_groups = ["18-24", "25-34", "35-44", "45-54", "55+"]
    age_weights = [0.20, 0.35, 0.22, 0.15, 0.08]

    behavior_profiles = [
        "highly_engaged",
        "moderately_engaged",
        "low_engagement",
        "dropout",
    ]
    behavior_weights = [0.20, 0.35, 0.30, 0.15]

    users = []

    for user_id in range(1, NUM_USERS + 1):
        signup_date = START_DATE + timedelta(
            days=random.randint(0, 89)
        )

        users.append(
            {
                "user_id": user_id,
                "signup_date": signup_date.date(),
                "fitness_level": random.choices(
                    fitness_levels,
                    weights=fitness_weights,
                    k=1,
                )[0],
                "age_group": random.choices(
                    age_groups,
                    weights=age_weights,
                    k=1,
                )[0],
                "behavior_profile": random.choices(
                    behavior_profiles,
                    weights=behavior_weights,
                    k=1,
                )[0],
            }
        )

    return pd.DataFrame(users)


def generate_app_events(users_df: pd.DataFrame) -> pd.DataFrame:
    """Generate onboarding and engagement events."""

    events = []

    profile_probabilities = {
        "highly_engaged": {
            "goal_created": 0.95,
            "workout_plan_viewed": 0.92,
            "reminder_enabled": 0.75,
        },
        "moderately_engaged": {
            "goal_created": 0.85,
            "workout_plan_viewed": 0.75,
            "reminder_enabled": 0.50,
        },
        "low_engagement": {
            "goal_created": 0.60,
            "workout_plan_viewed": 0.40,
            "reminder_enabled": 0.20,
        },
        "dropout": {
            "goal_created": 0.25,
            "workout_plan_viewed": 0.10,
            "reminder_enabled": 0.05,
        },
    }

    for _, user in users_df.iterrows():
        user_id = int(user["user_id"])
        signup_date = pd.Timestamp(user["signup_date"])
        profile = user["behavior_profile"]

        events.append(
            {
                "user_id": user_id,
                "event_date": signup_date.date(),
                "event_name": "account_created",
            }
        )

        probabilities = profile_probabilities[profile]

        for event_name, probability in probabilities.items():
            if random.random() < probability:
                event_date = signup_date + timedelta(
                    days=random.randint(0, 3)
                )

                events.append(
                    {
                        "user_id": user_id,
                        "event_date": event_date.date(),
                        "event_name": event_name,
                    }
                )

    return pd.DataFrame(events)


def generate_workouts(users_df: pd.DataFrame) -> pd.DataFrame:
    """Generate eight weeks of workout activity."""

    workout_types = [
        "strength",
        "cardio",
        "yoga",
        "mobility",
        "hiit",
    ]

    weekly_ranges = {
        "highly_engaged": (3, 5),
        "moderately_engaged": (1, 3),
        "low_engagement": (0, 1),
        "dropout": (0, 0),
    }

    workouts = []
    workout_id = 1

    for _, user in users_df.iterrows():
        user_id = int(user["user_id"])
        signup_date = pd.Timestamp(user["signup_date"])
        profile = user["behavior_profile"]
        fitness_level = user["fitness_level"]

        minimum, maximum = weekly_ranges[profile]

        for week_number in range(8):
            workout_count = random.randint(minimum, maximum)

            for _ in range(workout_count):
                workout_date = signup_date + timedelta(
                    days=(week_number * 7) + random.randint(0, 6)
                )

                duration = random.choice([15, 20, 30, 45, 60])
                workout_type = random.choice(workout_types)

                completion_probability = 0.85

                if fitness_level == "beginner":
                    completion_probability -= 0.10

                if duration >= 45:
                    completion_probability -= 0.15

                if profile == "low_engagement":
                    completion_probability -= 0.20

                completed = int(
                    random.random()
                    < max(completion_probability, 0.05)
                )

                workouts.append(
                    {
                        "workout_id": workout_id,
                        "user_id": user_id,
                        "event_date": workout_date.date(),
                        "workout_type": workout_type,
                        "duration_minutes": duration,
                        "completed": completed,
                    }
                )

                workout_id += 1

    return pd.DataFrame(workouts)


def main() -> None:
    users_df = generate_users()
    app_events_df = generate_app_events(users_df)
    workouts_df = generate_workouts(users_df)

    users_df.to_csv(
        RAW_DATA_FOLDER / "users.csv",
        index=False,
    )

    app_events_df.to_csv(
        RAW_DATA_FOLDER / "app_events.csv",
        index=False,
    )

    workouts_df.to_csv(
        RAW_DATA_FOLDER / "workout_events.csv",
        index=False,
    )

    print("Synthetic data successfully generated.")
    print(f"Users: {len(users_df):,}")
    print(f"App events: {len(app_events_df):,}")
    print(f"Workout events: {len(workouts_df):,}")
    print(f"Output folder: {RAW_DATA_FOLDER}")


if __name__ == "__main__":
    main()