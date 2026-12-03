"""add businesses slug

Revision ID: 49182dd8db94
Revises: e125a09dbcbd
Create Date: 2026-12-03 15:50:45.392382

"""

from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "49182dd8db94"
down_revision: Union[str, Sequence[str], None] = "e125a09dbcbd"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "businesses",
        sa.Column("slug", sqlmodel.sql.sqltypes.AutoString(length=50), nullable=True),
    )

    op.execute("UPDATE businesses SET slug = 'business-' || left(id::text, 8)")
    op.alter_column("businesses", "slug", nullable=False)
    op.create_unique_constraint("businesses_slug_unique", "businesses", ["slug"])
    op.create_check_constraint(
        "businesses_slug_format",
        "businesses",
        "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' AND length(slug) >= 3",
    )


def downgrade() -> None:
    """Downgrade schema."""
    bind = op.get_bind()
    custom_slug = bind.execute(
        sa.text(
            "SELECT count(*) FROM businesses "
            "WHERE slug <> 'business-' || left(id::text, 8)"
        )
    ).scalar_one()
    if custom_slug:
        raise RuntimeError(
            f"Cannot downgrade: {custom_slug} business(es) have a custom slug. "
            "Dropping the column would break the booking links they already "
            "shared. Restore the default slugs manually first."
        )
    op.drop_constraint("businesses_slug_format", "businesses", type_="check")
    op.drop_constraint("businesses_slug_unique", "businesses", type_="unique")
    op.drop_column("businesses", "slug")
