"""Initial target schema; frozen independently of future ORM model changes."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("students",
        sa.Column("student_code", sa.String(20), primary_key=True),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("source_updated_at", sa.DateTime(), nullable=False), mysql_engine="InnoDB")
    op.create_table("payments",
        sa.Column("payment_id", sa.String(40), primary_key=True),
        sa.Column("student_code", sa.String(20), sa.ForeignKey("students.student_code"), nullable=False),
        sa.Column("amount", sa.Numeric(15, 2), nullable=False),
        sa.Column("payment_date", sa.Date(), nullable=False),
        sa.Column("source_updated_at", sa.DateTime(), nullable=False), mysql_engine="InnoDB")
    op.create_table("etl_runs",
        sa.Column("run_id", sa.String(36), primary_key=True),
        sa.Column("upload_id", sa.String(36), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("current_step", sa.String(20), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("finished_at", sa.DateTime()),
        sa.Column("stats", sa.JSON(), nullable=False),
        sa.Column("error", sa.Text()), mysql_engine="InnoDB")
    op.create_table("etl_locks",
        sa.Column("lock_id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("active_run_id", sa.String(36)), mysql_engine="InnoDB")
    op.create_table("etl_rejections",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("etl_runs.run_id"), nullable=False),
        sa.Column("source", sa.String(20), nullable=False),
        sa.Column("source_row", sa.String(80), nullable=False),
        sa.Column("raw_data", sa.JSON(), nullable=False),
        sa.Column("error_code", sa.String(40), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False), mysql_engine="InnoDB")
    op.create_index("ix_etl_rejections_run_id", "etl_rejections", ["run_id"])
    op.create_table("etl_load_results",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("etl_runs.run_id"), nullable=False),
        sa.Column("entity", sa.String(20), nullable=False),
        sa.Column("business_key", sa.String(40), nullable=False),
        sa.Column("action", sa.String(30), nullable=False), mysql_engine="InnoDB")
    op.create_index("ix_etl_load_results_run_id", "etl_load_results", ["run_id"])


def downgrade():
    raise RuntimeError("Initial schema downgrade would delete demo history. Use an isolated database for testing.")
