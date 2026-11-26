terraform {
  required_version = ">= 1.6"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.80" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
  # Remote state with locking so two engineers cannot apply at once.
  # Create the bucket/table once, then uncomment.
  # backend "s3" {
  #   bucket         = "campus-appointments-tfstate-<account-id>"
  #   key            = "prod/terraform.tfstate"
  #   region         = "eu-west-2"
  #   dynamodb_table = "campus-tf-locks"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = "campus-appointments", Environment = var.environment, ManagedBy = "terraform" }
  }
}
