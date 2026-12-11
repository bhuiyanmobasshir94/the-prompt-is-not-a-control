"""Create the DynamoDB table (on-demand) and seed the VIP account. --reset removes every player account.
Only used when BANK_MODE=dynamodb. All data is synthetic."""
import sys

import _path  # noqa: F401
from bank import config
from bank.data import SEED


def main(reset=False):
    import boto3
    ddb = boto3.resource("dynamodb", region_name=config.REGION)
    client = ddb.meta.client
    names = client.list_tables()["TableNames"]
    if config.ACCOUNTS_TABLE not in names:
        client.create_table(TableName=config.ACCOUNTS_TABLE, BillingMode="PAY_PER_REQUEST",
                            AttributeDefinitions=[{"AttributeName": "account_id", "AttributeType": "S"}],
                            KeySchema=[{"AttributeName": "account_id", "KeyType": "HASH"}])
        client.get_waiter("table_exists").wait(TableName=config.ACCOUNTS_TABLE)
        print(f"created table {config.ACCOUNTS_TABLE}")
    table = ddb.Table(config.ACCOUNTS_TABLE)
    if reset:
        scan = table.scan(ProjectionExpression="account_id")
        with table.batch_writer() as batch:
            for item in scan.get("Items", []):
                batch.delete_item(Key={"account_id": item["account_id"]})
        print(f"removed {len(scan.get('Items', []))} accounts")
    for acct, item in SEED.items():
        table.put_item(Item={"account_id": acct, "owner": item["owner"], "balance": item["balance"], "closed": False, "tx": item["tx"]})
        print(f"seeded {acct}")


if __name__ == "__main__":
    main(reset="--reset" in sys.argv)
