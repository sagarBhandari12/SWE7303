#!/usr/bin/env python3
"""Stub `aws` CLI for testing deploy/rollback script LOGIC without AWS.

It simulates the few ECS calls the scripts make, keeping state in
$FAKE_AWS_STATE (JSON). FAKE_AWS_MODE=healthy makes a new deployment
complete; FAKE_AWS_MODE=autorollback simulates the ECS circuit breaker
rolling back to the previous task definition. Every call is appended to
$FAKE_AWS_LOG so tests can assert what the scripts did.
This is a test double - it proves nothing about real AWS behaviour.
"""
import json
import os
import sys

state_path, log_path = os.environ["FAKE_AWS_STATE"], os.environ["FAKE_AWS_LOG"]
state = json.load(open(state_path))
args = sys.argv[1:]
open(log_path, "a").write(" ".join(args) + "\n")


def arg(name):
    return args[args.index(name) + 1] if name in args else None


def save():
    json.dump(state, open(state_path, "w"))


cmd = " ".join(args[:2])
arn = "arn:aws:ecs:eu-west-2:000000000000:task-definition/campus-booking-service:{}"
if cmd == "ecs describe-services":
    query = arg("--query") or ""
    if "deployments" in query:
        if state.get("bake_polls", 0) > 0:       # simulate the alarm bake period
            state["bake_polls"] -= 1
            save()
            print(f"IN_PROGRESS\t{state['primary']}")
        else:
            print(f"{state['rollout']}\t{state['primary']}")
    else:
        print(state["current"])
elif cmd == "ecs describe-task-definition":
    print(json.dumps({"family": "campus-booking-service", "taskDefinitionArn": state["current"], "revision": 1,
                      "containerDefinitions": [{"name": "booking-service", "image": "old",
                                                "environment": [{"name": "APP_VERSION", "value": "old"}]}]}))
elif cmd == "ecs register-task-definition":
    body = json.loads(arg("--cli-input-json"))
    state["revision"] += 1
    state["registered"] = body["containerDefinitions"][0]["image"]
    print(arn.format(state["revision"]))
    save()
elif cmd == "ecs update-service":
    target = arg("--task-definition")
    target = target if target.startswith("arn:") else arn.format(target.rsplit(":", 1)[1])
    if os.environ.get("FAKE_AWS_MODE") == "autorollback" and target != state["current"]:
        state.update(primary=state["current"], rollout="COMPLETED")   # ECS reverted it
    else:
        state.update(current=target, primary=target, rollout="COMPLETED")
        if os.environ.get("FAKE_AWS_MODE") == "baking":
            state["bake_polls"] = 3
    save()
elif cmd == "ecs wait":
    pass
else:
    sys.exit(f"fake aws: unsupported call {args}")
