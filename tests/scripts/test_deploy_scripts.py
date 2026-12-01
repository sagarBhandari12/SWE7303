"""Tests for scripts/deploy_service.sh and scripts/rollback_service.sh using a
stub AWS CLI (tests/scripts/fake_aws.py). They verify the scripts' decisions,
not AWS itself. Requires bash and jq.   Run: python -m pytest tests/scripts
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ARN = "arn:aws:ecs:eu-west-2:000000000000:task-definition/campus-booking-service:{}"
pytestmark = pytest.mark.skipif(shutil.which("jq") is None, reason="jq not installed")


@pytest.fixture()
def env(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "aws").symlink_to(ROOT / "tests/scripts/fake_aws.py")
    state = tmp_path / "state.json"
    state.write_text(json.dumps({"current": ARN.format(41), "primary": ARN.format(41),
                                 "rollout": "COMPLETED", "revision": 41}))
    return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "FAKE_AWS_STATE": str(state),
            "FAKE_AWS_LOG": str(tmp_path / "calls.log"), "ECS_CLUSTER": "campus-prod",
            "ECR_REGISTRY": "000000000000.dkr.ecr.eu-west-2.amazonaws.com", "AWS_REGION": "eu-west-2"}


def run(script, *args, env):
    return subprocess.run(["bash", str(ROOT / "scripts" / script), *args], env=env,
                          capture_output=True, text=True)


def test_s01_successful_deploy_registers_new_image_and_returns_previous_revision(env):
    r = run("deploy_service.sh", "booking-service", "abc123", env={**env, "FAKE_AWS_MODE": "healthy"})
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip().splitlines()[-1] == ARN.format(41)          # rollback target for Jenkins
    state = json.loads(Path(env["FAKE_AWS_STATE"]).read_text())
    assert state["registered"].endswith("/campus/booking-service:abc123")
    assert state["current"] == ARN.format(42)


def test_s02_deploy_fails_when_ecs_rolled_back_automatically(env):
    r = run("deploy_service.sh", "booking-service", "bad999", env={**env, "FAKE_AWS_MODE": "autorollback"})
    assert r.returncode == 1
    assert "ECS rolled back" in r.stderr
    assert json.loads(Path(env["FAKE_AWS_STATE"]).read_text())["current"] == ARN.format(41)


def test_s06_deploy_waits_for_bake_period_instead_of_failing(env):
    # Regression test for Jenkins build #15: IN_PROGRESS after "stable" is not a failure.
    r = run("deploy_service.sh", "booking-service", "abc123",
            env={**env, "FAKE_AWS_MODE": "baking", "BAKE_POLL_SECONDS": "0"})
    assert r.returncode == 0, r.stderr
    assert json.loads(Path(env["FAKE_AWS_STATE"]).read_text())["current"] == ARN.format(42)


def test_s03_rollback_without_target_goes_to_previous_revision(env):
    run("deploy_service.sh", "booking-service", "abc123", env={**env, "FAKE_AWS_MODE": "healthy"})
    r = run("rollback_service.sh", "booking-service", env=env)
    assert r.returncode == 0, r.stderr
    assert "update-service --cluster campus-prod --service booking-service --task-definition " \
           "campus-booking-service:41" in Path(env["FAKE_AWS_LOG"]).read_text()


def test_s04_rollback_to_explicit_task_definition(env):
    r = run("rollback_service.sh", "booking-service", ARN.format(39), env=env)
    assert r.returncode == 0, r.stderr
    assert json.loads(Path(env["FAKE_AWS_STATE"]).read_text())["current"] == ARN.format(39)


def test_s05_changed_services_selects_only_touched_service(tmp_path):
    repo = tmp_path / "r"
    shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(".git", "docs", "*.db", "node_modules"))
    git = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, text=True).stdout
    git("init", "-q"); git("add", "-A")
    git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qm", "base")
    base = git("rev-parse", "HEAD").strip()
    (repo / "services/notification-service/app/models.py").write_text("# change\n", encoding="utf-8")
    git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qam", "notif only")
    out = subprocess.run(["bash", "scripts/changed_services.sh", base], cwd=repo,
                         capture_output=True, text=True).stdout.split()
    assert out == ["notification-service"]
