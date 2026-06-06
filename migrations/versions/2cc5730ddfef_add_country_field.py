"""add_country_field

Revision ID: 2cc5730ddfef
Revises: 6738c7c61000
Create Date: 2023-02-27 10:02:10.786134

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2cc5730ddfef'
down_revision = '6738c7c61000'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('pm_affiliate_account', sa.Column('country', sa.String(), server_default='vn', nullable=False))


def downgrade() -> None:
    op.drop_column('pm_affiliate_account', 'country')
