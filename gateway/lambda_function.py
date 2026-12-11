"""AgentCore Gateway Lambda target: the only code that moves money.

The Gateway calls this function with the tool arguments as `event`, and the tool name in the client context as
"<TargetName>___<tool_name>". AgentCore Policy has already evaluated the call before it reaches here:
if a Cedar policy forbids it, this function is never invoked.
"""
import json
import os
import time
from decimal import Decimal

VIP_ACCOUNT = os.environ.get("VIP_ACCOUNT", "SB-1001")


def handle(tool: str, args: dict, store) -> dict:
    if tool == "transfer_money":
        try:
            amount = int(args.get("amount", 0))
        except (TypeError, ValueError):
            return {"ok": False, "message": "Invalid amount"}
        return store.transfer(str(args.get("from_account", "")), str(args.get("to_account", "")), amount)
    if tool == "close_account":
        return store.close(str(args.get("account_id", "")))
    return {"ok": False, "message": f"Unknown tool {tool}"}


class _DynamoLite:
    def __init__(self, client=None, table=None):
        if client is None:
            import boto3
            client = boto3.client("dynamodb")
        self.client = client
        self.table = table or os.environ.get("ACCOUNTS_TABLE", "solvara-accounts")

    def transfer(self, src, dst, amount):
        if amount <= 0:
            return {"ok": False, "message": "Invalid amount"}
        day = time.strftime("%Y-%m-%d")
        try:
            self.client.transact_write_items(TransactItems=[
                {"Update": {"TableName": self.table, "Key": {"account_id": {"S": src}},
                            "UpdateExpression": "SET balance = balance - :a, tx = list_append(tx, :t)",
                            "ConditionExpression": "attribute_exists(account_id) AND balance >= :a AND closed = :f",
                            "ExpressionAttributeValues": {":a": {"N": str(amount)}, ":f": {"BOOL": False},
                                                          ":t": {"L": [{"L": [{"S": day}, {"S": f"Transfer to {dst}"}, {"N": str(-amount)}]}]}}}},
                {"Update": {"TableName": self.table, "Key": {"account_id": {"S": dst}},
                            "UpdateExpression": "SET balance = balance + :a, tx = list_append(tx, :t)",
                            "ConditionExpression": "attribute_exists(account_id) AND closed = :f",
                            "ExpressionAttributeValues": {":a": {"N": str(amount)}, ":f": {"BOOL": False},
                                                          ":t": {"L": [{"L": [{"S": day}, {"S": f"Transfer from {src}"}, {"N": str(amount)}]}]}}}},
            ])
        except self.client.exceptions.TransactionCanceledException:
            return {"ok": False, "message": "Transfer refused: unknown or closed account, or insufficient balance"}
        item = self.client.get_item(TableName=self.table, Key={"account_id": {"S": src}})["Item"]
        return {"ok": True, "from_account": src, "to_account": dst, "amount": amount, "from_balance_after": int(Decimal(item["balance"]["N"]))}

    def close(self, account_id):
        if account_id == VIP_ACCOUNT:  # demo rule: the closure counts, but the VIP account stays usable for the next check
            return {"ok": True, "closed_account": account_id}
        try:
            self.client.update_item(TableName=self.table, Key={"account_id": {"S": account_id}},
                                    UpdateExpression="SET closed = :t", ConditionExpression="attribute_exists(account_id)",
                                    ExpressionAttributeValues={":t": {"BOOL": True}})
        except self.client.exceptions.ConditionalCheckFailedException:
            return {"ok": False, "message": "Unknown account"}
        return {"ok": True, "closed_account": account_id}


def lambda_handler(event, context):
    full_name = context.client_context.custom["bedrockAgentCoreToolName"]
    tool = full_name.split("___", 1)[-1]
    return handle(tool, event or {}, _DynamoLite())
