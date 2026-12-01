# Amazon RDS for PostgreSQL, private, encrypted, with automated backups.
# One instance hosts three logical databases (users_db, bookings_db,
# notifications_db), created by the services themselves on first start
# (app/db.py ensure_database): data ownership is separated per service while keeping
# cost acceptable for this project (trade-off discussed in report 5.3).
resource "aws_db_subnet_group" "main" {
  name       = local.name
  subnet_ids = module.vpc.private_subnets
}

resource "aws_db_instance" "main" {
  identifier                 = local.name
  engine                     = "postgres"
  engine_version             = "16"
  instance_class             = var.db_instance_class
  allocated_storage          = 20
  max_allocated_storage      = 100
  storage_encrypted          = true
  db_name                    = "users_db"
  username                   = "campus_admin"
  password                   = random_password.db.result
  db_subnet_group_name       = aws_db_subnet_group.main.name
  vpc_security_group_ids     = [aws_security_group.rds.id]
  publicly_accessible        = false
  multi_az                   = var.db_multi_az
  backup_retention_period    = 7 # point-in-time recovery for the last 7 days
  deletion_protection        = var.db_deletion_protection
  auto_minor_version_upgrade = true
  skip_final_snapshot        = var.db_skip_final_snapshot
  final_snapshot_identifier  = "${local.name}-final"
}
