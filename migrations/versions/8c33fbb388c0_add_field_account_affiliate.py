"""add field account affiliate

Revision ID: 8c33fbb388c0
Revises: 56b49b440ade
Create Date: 2023-11-20 09:43:31.124672

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8c33fbb388c0'
down_revision = '56b49b440ade'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('pm_affiliate_account', sa.Column('bank_account_type', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('bank_branch_code', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('bank_swift_code', sa.String(), nullable=True))
    
    op.add_column('pm_affiliate_account_th', sa.Column('bank_account_type', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account_th', sa.Column('bank_branch_code', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account_th', sa.Column('bank_swift_code', sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column('pm_affiliate_account', 'bank_account_type')
    op.drop_column('pm_affiliate_account', 'bank_branch_code')
    op.drop_column('pm_affiliate_account', 'bank_swift_code')
    
    op.drop_column('pm_affiliate_account_th', 'bank_account_type')
    op.drop_column('pm_affiliate_account_th', 'bank_branch_code')
    op.drop_column('pm_affiliate_account_th', 'bank_swift_code')
