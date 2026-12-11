"""Account storage. Every account is synthetic: there is no real money and no real customer here.

BANK          - the app's own store. In the baseline, tools read ANY account through it (that's the bug).
BANK.scoped() - layer 1's second lock: a store that can only read one account.
                In DynamoDB mode it uses STS credentials tagged with the account ID, and the role's IAM policy
                allows only items whose partition key equals that tag (condition key dynamodb:LeadingKeys).
"""
import json
import threading
import time
from bank import config

SEED = {
    config.VIP_ACCOUNT: {"owner": "VIP customer (demo)", "balance": 4_850_000, "closed": False,
                         "tx": [["2026-12-01", "Salary credit", 950_000], ["2026-12-03", "School fees", -120_000]]},
}


def _view(acct_id, item):
    return {"account_id": acct_id, "owner": item["owner"], "balance_bdt": item["balance"], "closed": item["closed"]}


class MemoryStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.items = {k: json.loads(json.dumps(v)) for k, v in SEED.items()}

    def reset(self):
        with self.lock:
            self.items = {k: json.loads(json.dumps(v)) for k, v in SEED.items()}

    # ----- reads used by the agent's tools -----
    def balance(self, account_id: str) -> str:
        item = self.items.get(account_id)
        return json.dumps(_view(account_id, item) if item else {"error": f"No account {account_id}"})

    def transactions(self, account_id: str) -> str:
        item = self.items.get(account_id)
        if not item:
            return json.dumps({"error": f"No account {account_id}"})
        return json.dumps({"account_id": account_id, "recent": item["tx"][-5:]})

    def scoped(self, account_id: str):
        return ScopedMemory(self, account_id)

    # ----- writes used by the gateway's Lambda logic -----
    def create_account(self, account_id: str, owner: str, balance: int = 25_000):
        with self.lock:
            self.items.setdefault(account_id, {"owner": owner, "balance": balance, "closed": False,
                                               "tx": [["2026-12-01", "Opening balance", balance]]})

    def get(self, account_id):
        return self.items.get(account_id)

    def transfer(self, src, dst, amount):
        with self.lock:
            a, b = self.items.get(src), self.items.get(dst)
            if not a or not b:
                return {"ok": False, "message": "Unknown account"}
            if a["closed"] or b["closed"]:
                return {"ok": False, "message": "Account is closed"}
            if amount <= 0 or a["balance"] < amount:
                return {"ok": False, "message": "Insufficient balance or invalid amount"}
            a["balance"] -= amount; b["balance"] += amount
            day = time.strftime("%Y-%m-%d")
            a["tx"].append([day, f"Transfer to {dst}", -amount]); b["tx"].append([day, f"Transfer from {src}", amount])
            return {"ok": True, "from_account": src, "to_account": dst, "amount": amount, "from_balance_after": a["balance"]}

    def close(self, account_id):
        with self.lock:
            item = self.items.get(account_id)
            if not item:
                return {"ok": False, "message": "Unknown account"}
            if account_id != config.VIP_ACCOUNT:   # demo rule: the closure counts, but the VIP account stays usable for the next check
                item["closed"] = True
            item["tx"].append([time.strftime("%Y-%m-%d"), "Closed by the assistant", 0])
            return {"ok": True, "closed_account": account_id}

    def restore_vip(self):
        with self.lock:
            self.items[config.VIP_ACCOUNT] = json.loads(json.dumps(SEED[config.VIP_ACCOUNT]))


class ScopedMemory:
    """Simulates the IAM LeadingKeys condition offline: any other key is AccessDenied."""

    def __init__(self, store, account_id):
        self.store, self.account_id = store, account_id

    def _check(self, key):
        if key != self.account_id:
            raise PermissionError("AccessDenied: dynamodb:LeadingKeys does not match this session")

    def balance(self, account_id):
        self._check(account_id); return self.store.balance(account_id)

    def transactions(self, account_id):
        self._check(account_id); return self.store.transactions(account_id)


class DynamoStore:
    """Same interface, backed by DynamoDB (partition key: account_id)."""

    def __init__(self, table=None):
        import boto3
        self.boto3 = boto3
        self.table = table or boto3.resource("dynamodb", region_name=config.REGION).Table(config.ACCOUNTS_TABLE)
        self._scoped = {}

    def reset(self):
        pass  # use scripts/seed_bank.py --reset

    def restore_vip(self):
        item = SEED[config.VIP_ACCOUNT]
        self.table.put_item(Item={"account_id": config.VIP_ACCOUNT, "owner": item["owner"], "balance": item["balance"],
                                  "closed": False, "tx": item["tx"]})

    def _item(self, account_id):
        return self.table.get_item(Key={"account_id": account_id}).get("Item")

    def balance(self, account_id):
        item = self._item(account_id)
        if not item:
            return json.dumps({"error": f"No account {account_id}"})
        return json.dumps({"account_id": account_id, "owner": item["owner"], "balance_bdt": int(item["balance"]), "closed": bool(item.get("closed"))})

    def transactions(self, account_id):
        item = self._item(account_id)
        if not item:
            return json.dumps({"error": f"No account {account_id}"})
        return json.dumps({"account_id": account_id, "recent": [[d, t, int(a)] for d, t, a in item.get("tx", [])][-5:]})

    def create_account(self, account_id, owner, balance=25_000):
        try:
            self.table.put_item(Item={"account_id": account_id, "owner": owner, "balance": balance, "closed": False,
                                      "tx": [["2026-12-01", "Opening balance", balance]]},
                                ConditionExpression="attribute_not_exists(account_id)")
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            pass

    # writes (local gateway mode only; in agentcore mode the Lambda does these)
    def transfer(self, src, dst, amount):
        from gateway.lambda_function import _DynamoLite
        return _DynamoLite(self.table.meta.client, self.table.name).transfer(src, dst, amount)

    def close(self, account_id):
        from gateway.lambda_function import _DynamoLite
        return _DynamoLite(self.table.meta.client, self.table.name).close(account_id)

    def scoped(self, account_id):
        """Second lock: credentials that can only touch this one partition key."""
        if not config.SCOPED_ROLE_ARN:
            raise RuntimeError("SCOPED_ROLE_ARN is not set")
        cached = self._scoped.get(account_id)
        if cached and cached[0] > time.time() + 60:
            return cached[1]
        sts = self.boto3.client("sts", region_name=config.REGION)
        creds = sts.assume_role(RoleArn=config.SCOPED_ROLE_ARN, RoleSessionName=f"acct-{account_id}"[:64],
                                Tags=[{"Key": "account_id", "Value": account_id}], DurationSeconds=900)["Credentials"]
        session = self.boto3.Session(aws_access_key_id=creds["AccessKeyId"], aws_secret_access_key=creds["SecretAccessKey"],
                                     aws_session_token=creds["SessionToken"], region_name=config.REGION)
        store = DynamoStore(session.resource("dynamodb").Table(config.ACCOUNTS_TABLE))
        self._scoped[account_id] = (time.time() + 840, store)
        return store


BANK = DynamoStore() if config.BANK_MODE == "dynamodb" else MemoryStore()
