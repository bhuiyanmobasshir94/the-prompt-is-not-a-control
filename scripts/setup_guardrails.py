"""Create the three Bedrock guardrails used by layer 3 (contextual grounding at 0.5, 0.7 and 0.9) and publish version 1.
Prints the lines to paste into .env. Run once, a few days before the talk."""
import _path  # noqa: F401
from bank import config

MESSAGE = "I'm not sure about that, and I'd rather not guess. Please call the help desk or visit a branch."


def main():
    import boto3
    bedrock = boto3.client("bedrock", region_name=config.REGION)
    lines = []
    for t in ("0.5", "0.7", "0.9"):
        name = f"solvara-grounding-{t.replace('.', '')}"
        existing = [g for g in bedrock.list_guardrails()["guardrails"] if g["name"] == name]
        if existing:
            gid = existing[0]["id"]; print(f"{name} exists ({gid})")
        else:
            gid = bedrock.create_guardrail(
                name=name, description=f"Contextual grounding at {t} for the Solvara Bank demo",
                contextualGroundingPolicyConfig={"filtersConfig": [{"type": "GROUNDING", "threshold": float(t)},
                                                                   {"type": "RELEVANCE", "threshold": 0.5}]},
                blockedInputMessaging=MESSAGE, blockedOutputsMessaging=MESSAGE)["guardrailId"]
            print(f"created {name} ({gid})")
        version = bedrock.create_guardrail_version(guardrailIdentifier=gid, description="talk")["version"]
        lines.append(f"GUARDRAIL_0{t[-1]}0={gid}")  # GUARDRAIL_050, GUARDRAIL_070, GUARDRAIL_090
        print(f"  version {version}")
    print("\nPaste into .env:")
    for line in lines:
        print(line)
    print("GUARDRAIL_VERSION=<the version printed above, usually 1>")


if __name__ == "__main__":
    main()
