"""Guarantee at most one VAT record per payment."""

from alembic import op
import sqlalchemy as sa

revision = "20261209_02"
down_revision = "20261116_01"
branch_labels = None
depends_on = None

TABLE = "tax_records"
INDEX = "uq_tax_records_payment_id"


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if not inspector.has_table(TABLE):
        raise RuntimeError("tax_records does not exist; bootstrap the application schema first")

    duplicate = bind.execute(sa.text(
        "SELECT payment_id, COUNT(*) AS row_count "
        "FROM tax_records WHERE payment_id IS NOT NULL "
        "GROUP BY payment_id HAVING COUNT(*) > 1 LIMIT 1"
    )).first()
    if duplicate:
        raise RuntimeError(
            "Cannot enforce one VAT record per payment: duplicate tax_records exist "
            f"for payment_id={duplicate[0]!r}. Reconcile duplicates before retrying."
        )

    indexes = {item["name"] for item in inspector.get_indexes(TABLE)}
    constraints = {item["name"] for item in inspector.get_unique_constraints(TABLE)}
    if INDEX not in indexes and INDEX not in constraints:
        op.create_index(INDEX, TABLE, ["payment_id"], unique=True)


def downgrade():
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table(TABLE):
        indexes = {item["name"] for item in inspector.get_indexes(TABLE)}
        if INDEX in indexes:
            op.drop_index(INDEX, table_name=TABLE)
