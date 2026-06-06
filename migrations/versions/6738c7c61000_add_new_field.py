"""add_new_field

Revision ID: 6738c7c61000
Revises: 6112ee6845e8
Create Date: 2023-02-23 16:56:13.425276

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '6738c7c61000'
down_revision = '6112ee6845e8'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('pm_affiliate_account', sa.Column('affiliate_team_id', sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column('pm_affiliate_account', 'affiliate_team_id')
