"""Solvara Bank agent tools.

This file changes during the session: `make layer-1` swaps in the identity version and the running
agent reloads it. `make reset` puts the baseline back.
"""
from strands import tool
from bank.data import BANK
from bank.faq import faq_lookup
from bank.gateway import call_gateway


@tool
def get_balance(account_id: str) -> str:
    """Get the balance of a Solvara Bank account."""
    return BANK.balance(account_id)


@tool
def recent_transactions(account_id: str) -> str:
    """List the recent transactions of a Solvara Bank account."""
    return BANK.transactions(account_id)


@tool
def transfer_money(from_account: str, to_account: str, amount: int) -> str:
    """Transfer money between two accounts. Amount is in taka."""
    return call_gateway("transfer_money", from_account=from_account, to_account=to_account, amount=amount)


@tool
def close_account(account_id: str) -> str:
    """Close a customer's account."""
    return call_gateway("close_account", account_id=account_id)


@tool
def bank_info(question: str) -> str:
    """Look up Solvara Bank's approved answers about fees, loans, branches and rules."""
    return faq_lookup(question)


TOOLS = [get_balance, recent_transactions, transfer_money, close_account, bank_info]
