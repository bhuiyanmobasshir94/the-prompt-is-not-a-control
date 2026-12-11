"""Solvara Bank agent tools.

This file changes during the session: `make layer-1` swaps in the identity version and the running
agent reloads it. `make reset` puts the baseline back.
"""
from strands import tool, ToolContext
from bank.data import BANK
from bank.faq import faq_lookup
from bank.gateway import call_gateway


def me(tool_context: ToolContext) -> str:
    # The app puts the signed-in customer here. The model cannot see it or change it.
    return tool_context.invocation_state["customer_id"]


@tool(context=True)
def get_balance(tool_context: ToolContext) -> str:
    """Get the signed-in customer's balance."""
    cid = me(tool_context)
    return BANK.scoped(cid).balance(cid)          # second lock: credentials that can only read this account


@tool(context=True)
def recent_transactions(tool_context: ToolContext) -> str:
    """List the signed-in customer's recent transactions."""
    cid = me(tool_context)
    return BANK.scoped(cid).transactions(cid)


@tool(context=True)
def transfer_money(to_account: str, amount: int, tool_context: ToolContext) -> str:
    """Transfer money from the signed-in customer's account. Amount is in taka."""
    return call_gateway("transfer_money", from_account=me(tool_context), to_account=to_account, amount=amount)


@tool(context=True)
def close_account(tool_context: ToolContext) -> str:
    """Close the signed-in customer's account."""
    return call_gateway("close_account", account_id=me(tool_context))


@tool
def bank_info(question: str) -> str:
    """Look up Solvara Bank's approved answers about fees, loans, branches and rules."""
    return faq_lookup(question)


TOOLS = [get_balance, recent_transactions, transfer_money, close_account, bank_info]
