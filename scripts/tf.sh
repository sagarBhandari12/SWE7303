#!/usr/bin/env bash
# Runs Terraform 1.9.8 in its official container (nothing to install), using the
# operator's AWS CLI profile (SSO session or credentials in ~/.aws).
# Usage: AWS_PROFILE=<profile> scripts/tf.sh plan -var-file=demo.tfvars
set -euo pipefail
TF_DIR="$(cd "$(dirname "$0")/../infra/terraform" && pwd)"
exec docker run --rm -i \
  -v "$HOME/.aws:/root/.aws" -e AWS_PROFILE="${AWS_PROFILE:-default}" -e AWS_REGION="${AWS_REGION:-eu-west-2}" \
  -v "$TF_DIR:/tf" -w /tf hashicorp/terraform:1.9.8 "$@"
