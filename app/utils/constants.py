
TIMEZONE = "Asia/Kolkata"

FREE_PLAN = "free"
PREMIUM_PLAN = "premium"
PRO_PLAN = "pro"

PLANS = {
    FREE_PLAN: {
        "name": "Free",
        "price": 0,
        "daily_limit": 5
    },

    PREMIUM_PLAN: {
        "name": "Premium",
        "price": 99,
        "daily_limit": 200
    },

    PRO_PLAN: {
        "name": "Pro",
        "price": 299,
        "daily_limit": 500
    }
}

MAX_QUESTION_LENGTH = 2000


QUIZ_QUESTION_LIMITS = {
    "free": 5,
    "premium": 10,
    "pro": 15
}

QUIZ_DIFFICULTIES = [
    "easy",
    "medium",
    "hard"
]

INTERVIEW_PLANS = [
    "premium",
    "pro"
]

MAX_INTERVIEW_ANSWER_LENGTH = 2000

