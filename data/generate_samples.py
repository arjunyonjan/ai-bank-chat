import json
import random

SAMPLES = [
    # ceo_info
    {"query": "who is the ceo of nabil bank", "intent": "ceo_info", "entities": [{"text": "ceo", "type": "position"}, {"text": "nabil bank", "type": "organization"}]},
    {"query": "who runs nabil bank", "intent": "ceo_info", "entities": [{"text": "nabil bank", "type": "organization"}]},
    {"query": "tell me about the chief executive of nabil", "intent": "ceo_info", "entities": [{"text": "chief executive", "type": "position"}, {"text": "nabil", "type": "organization"}]},
    # chairman_info
    {"query": "who is the chairman", "intent": "chairman_info", "entities": [{"text": "chairman", "type": "position"}]},
    {"query": "who heads nabil bank board", "intent": "chairman_info", "entities": [{"text": "nabil bank", "type": "organization"}]},
    # contact_info
    {"query": "what is your toll free number", "intent": "contact_info", "entities": [{"text": "toll free number", "type": "contact_type"}]},
    {"query": "how do i call customer care", "intent": "contact_info", "entities": [{"text": "customer care", "type": "service"}]},
    {"query": "what is nabil bank phone number", "intent": "contact_info", "entities": [{"text": "phone number", "type": "contact_type"}, {"text": "nabil bank", "type": "organization"}]},
    {"query": "can i email nabil bank", "intent": "contact_info", "entities": [{"text": "nabil bank", "type": "organization"}]},
    # bank_history
    {"query": "when was nabil bank founded", "intent": "bank_history", "entities": [{"text": "nabil bank", "type": "organization"}]},
    {"query": "what year did nabil start", "intent": "bank_history", "entities": [{"text": "nabil", "type": "organization"}]},
    {"query": "tell me about nabil bank history", "intent": "bank_history", "entities": [{"text": "nabil bank", "type": "organization"}]},
    # mobile_banking
    {"query": "what can i do with smartbank app", "intent": "mobile_banking", "entities": [{"text": "smartbank", "type": "product"}]},
    {"query": "how to pay bills using nabil app", "intent": "mobile_banking", "entities": [{"text": "nabil app", "type": "product"}]},
    {"query": "can i scan qr with smartbank", "intent": "mobile_banking", "entities": [{"text": "smartbank", "type": "product"}]},
    # branch_info
    {"query": "how many branches does nabil have", "intent": "branch_info", "entities": [{"text": "nabil", "type": "organization"}]},
    {"query": "is there a nabil branch in pokhara", "intent": "branch_info", "entities": [{"text": "pokhara", "type": "location"}]},
    # atm_info
    {"query": "how many atms", "intent": "atm_info", "entities": [{"text": "atms", "type": "service"}]},
    {"query": "where can i withdraw cash", "intent": "atm_info", "entities": [{"text": "cash", "type": "amount"}]},
    # headquarters
    {"query": "where is head office located", "intent": "headquarters", "entities": [{"text": "head office", "type": "location"}]},
    {"query": "what is the address of nabil center", "intent": "headquarters", "entities": [{"text": "nabil center", "type": "location"}]},
    # swift_code
    {"query": "what is nabil swift code", "intent": "swift_code", "entities": [{"text": "swift code", "type": "swift_code"}, {"text": "nabil", "type": "organization"}]},
    {"query": "give me bic code of nabil", "intent": "swift_code", "entities": [{"text": "bic code", "type": "swift_code"}, {"text": "nabil", "type": "organization"}]},
    # loan_query
    {"query": "what is home loan interest rate", "intent": "loan_query", "entities": [{"text": "home loan", "type": "loan_type"}, {"text": "interest rate", "type": "product"}]},
    {"query": "how to apply for personal loan", "intent": "loan_query", "entities": [{"text": "personal loan", "type": "loan_type"}]},
    {"query": "does nabil give education loan", "intent": "loan_query", "entities": [{"text": "education loan", "type": "loan_type"}]},
    {"query": "what documents needed for loan", "intent": "loan_query", "entities": [{"text": "documents", "type": "requirement"}]},
    {"query": "can i get gold loan from nabil", "intent": "loan_query", "entities": [{"text": "gold loan", "type": "loan_type"}, {"text": "nabil", "type": "organization"}]},
    {"query": "what are the business loan options", "intent": "loan_query", "entities": [{"text": "business loan", "type": "loan_type"}]},
    # account_info
    {"query": "what is savings account interest rate", "intent": "account_info", "entities": [{"text": "savings account", "type": "account_type"}, {"text": "interest rate", "type": "product"}]},
    {"query": "what is minimum balance for savings", "intent": "account_info", "entities": [{"text": "minimum balance", "type": "requirement"}, {"text": "savings", "type": "account_type"}]},
    {"query": "fixed deposit interest rate", "intent": "account_info", "entities": [{"text": "fixed deposit", "type": "account_type"}, {"text": "interest rate", "type": "product"}]},
    {"query": "how to check my account balance", "intent": "account_info", "entities": [{"text": "account balance", "type": "service"}]},
    # remittance
    {"query": "how to send money from usa", "intent": "remittance", "entities": [{"text": "money", "type": "amount"}, {"text": "usa", "type": "location"}]},
    {"query": "what is nremit", "intent": "remittance", "entities": [{"text": "nremit", "type": "product"}]},
    {"query": "send ten thousand to my father", "intent": "remittance", "entities": [{"text": "ten thousand", "type": "amount"}]},
    # card_services
    {"query": "how to apply for credit card", "intent": "card_services", "entities": [{"text": "credit card", "type": "card_type"}]},
    {"query": "what cards does nabil offer", "intent": "card_services", "entities": [{"text": "nabil", "type": "organization"}, {"text": "cards", "type": "card_type"}]},
    {"query": "tell me about debit card features", "intent": "card_services", "entities": [{"text": "debit card", "type": "card_type"}]},
    # card_loss
    {"query": "i lost my card help", "intent": "card_loss", "entities": [{"text": "card", "type": "card_type"}]},
    {"query": "how do i block my stolen atm card", "intent": "card_loss", "entities": [{"text": "atm card", "type": "card_type"}]},
    # account_opening
    {"query": "how to open a bank account", "intent": "account_opening", "entities": [{"text": "bank account", "type": "account_type"}]},
    {"query": "what documents needed to open account", "intent": "account_opening", "entities": [{"text": "documents", "type": "requirement"}, {"text": "account", "type": "account_type"}]},
    {"query": "what is minimum deposit to open savings", "intent": "account_opening", "entities": [{"text": "minimum deposit", "type": "requirement"}, {"text": "savings", "type": "account_type"}]},
    # complaint
    {"query": "i want to file a complaint", "intent": "complaint", "entities": []},
    {"query": "how do i report a problem", "intent": "complaint", "entities": []},
    # nri_services
    {"query": "nri account opening for non resident nepali", "intent": "nri_services", "entities": [{"text": "non resident nepali", "type": "person"}, {"text": "account", "type": "account_type"}]},
    {"query": "what is nri savings account", "intent": "nri_services", "entities": [{"text": "nri savings account", "type": "account_type"}]},
    # general
    {"query": "is nabil listed on nepal stock exchange", "intent": "general", "entities": [{"text": "nabil", "type": "organization"}, {"text": "nepal stock exchange", "type": "organization"}]},
    {"query": "what is nabil stock symbol", "intent": "general", "entities": [{"text": "stock symbol", "type": "product"}]},
    {"query": "what are today forex rates", "intent": "general", "entities": [{"text": "forex rates", "type": "product"}]},
]

with open("data/training_data.jsonl", "w") as f:
    for s in SAMPLES:
        f.write(json.dumps(s) + "\n")

print(f"Generated {len(SAMPLES)} training samples → data/training_data.jsonl")
