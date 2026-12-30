"""
Categories for LLM classification, and how CFPB issues and sub-issues map onto them.
The descriptions are based on the CFPB sub-issues listed under each issue.
"""

ISSUE_TO_CATEGORY = {
    "Problem with a purchase shown on your statement": "Purchase dispute",
    "Fees or interest": "Fees or interest",
    "Getting a credit card": "Opening a card",
    "Closing your account": "Closing an account",
    "Problem when making payments": "Payments",
    "Struggling to pay your bill": "Payments",
    "Incorrect information on your report": "Credit reporting",
    "Problem with a company's investigation into an existing problem": "Credit reporting",
    "Improper use of your report": "Credit reporting",
    "Unable to get your credit report or credit score": "Credit reporting",
    "Credit monitoring or identity theft protection services": "Credit reporting",
    "Problem with fraud alerts or security freezes": "Credit reporting",
    "Advertising and marketing, including promotional offers": "Rewards and promotions",
    "Trouble using your card": "Using the card",
    "Other features, terms, or problems": "Other",
}

# sub-issues that belong to a different category than their issue
SUB_ISSUE_OVERRIDES = {
    "Problem with rewards from credit card": "Rewards and promotions",
}

CATEGORY_DESCRIPTIONS = {
    "Purchase dispute": "A charge on the statement that the consumer disputes, did not make, "
                        "or was overcharged for, including disputes the company has not resolved.",
    "Fees or interest": "Fees, interest charges, or an unexpected increase in the interest rate.",
    "Opening a card": "A card opened without the consumer's consent, a card sent without applying, "
                      "an application that was denied or delayed, or trouble getting a working replacement card.",
    "Closing an account": "The company closed the account, or the consumer cannot close it.",
    "Payments": "Problems making a payment, not receiving a bill, or difficulty paying because of "
                "financial hardship or bankruptcy.",
    "Credit reporting": "Incorrect information on a credit report, disputes or investigations about the report, "
                        "unrecognized inquiries, fraud alerts, or credit monitoring services.",
    "Rewards and promotions": "Rewards, points or cash back, promotional terms that were not received, "
                              "or misleading advertising.",
    "Using the card": "The card cannot be used for purchases, the credit limit was not changed as requested, "
                      "or the account was sold to another company.",
    "Other": "Anything else, such as customer service, balance transfers, privacy, add-on products, "
             "arbitration, cash advances or convenience checks.",
}

CATEGORIES = list(CATEGORY_DESCRIPTIONS)

def cfpb_category(issue, sub_issue):
    """
    Map a complaint's CFPB issue and sub-issue to one of the categories.
    """
    if sub_issue in SUB_ISSUE_OVERRIDES:
        return SUB_ISSUE_OVERRIDES[sub_issue]
    
    return ISSUE_TO_CATEGORY[issue]