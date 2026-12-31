"""
Categories for classifying unresolved purchase disputes
Drafted from a reading of 25 dispute narratives (seed 7)
"""

PURCHASE_PROBLEMS = {
    "Unauthorized or fraudulent charge": "A charge the consumer did not make or allow, such as a stolen card, "
                                         "a hacked account or someone else using the card.",
    "Not as described or poor quality": "The consumer received the item or service but it was wrong, defective, "
                                        "not as advertised, or of poor quality.",
    "Refund or cancellation not honoured": "The merchant promised or owed a refund that never arrived, charged for a "
                                           "cancelled booking or subscription, or kept a deposit.",
    "Billing error": "The consumer was charged twice or charged the wrong amount.",
    "Item or service not received": "The consumer paid but the item was never delivered or the service never provided.",
    "Scam": "The consumer paid willingly but was deceived, for example by an impersonator or a fake business.",
    "Other or unclear": "None of the above, or not enough information to tell.",
}

HANDLING_PROBLEMS = {
    "Decided for the merchant": "The card company denied the dispute or ruled the consumer is responsible, "
                                "often after accepting the merchant's evidence.",
    "Documentation or deadline problem": "The dispute was denied or stalled for insufficient information, missed or "
                                         "unreasonable deadlines, requests the consumer never received, "
                                         "or no way to submit documents.",
    "Temporary credit taken back": "The card company credited the consumer and later reversed that credit.",
    "Sent back and forth": "The consumer was told to resolve it with the merchant, or was passed between "
                           "departments without a decision.",
    "No response or very slow": "The card company did not respond or took a very long time to act.",
    "Won but money not delivered": "The dispute was decided for the consumer, but the refund or credit "
                                   "was not received or was later charged again.",
    "Other or unclear": "None of the above, or not enough information to tell.",
}