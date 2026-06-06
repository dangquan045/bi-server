"""Added account fields

Revision ID: 6112ee6845e8
Revises: abde38a7328a
Create Date: 2023-02-17 15:44:09.202006

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '6112ee6845e8'
down_revision = 'abde38a7328a'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('pm_affiliate_account', sa.Column('utm_campaign', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('utm_medium', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('utm_source', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('utm_content', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('utm_term', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('lead_source', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('placement', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('channel', sa.String(), nullable=True))
    op.add_column('pm_affiliate_account', sa.Column('sub_channel', sa.String(), nullable=True))
    op.alter_column('pm_affiliate_reference', 'lead_id', existing_type=sa.VARCHAR(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'affiliate_id', existing_type=sa.INTEGER(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'full_name', existing_type=sa.VARCHAR(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'phone_number', existing_type=sa.VARCHAR(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'email', existing_type=sa.VARCHAR(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'package', existing_type=sa.VARCHAR(), nullable=False)
    op.alter_column('pm_affiliate_reference', 'amount', existing_type=sa.INTEGER(), nullable=False)


def downgrade() -> None:
    op.drop_constraint(None, 'pm_affiliate_reference', type_='foreignkey')
    op.alter_column('pm_affiliate_reference', 'amount', existing_type=sa.INTEGER(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'package', existing_type=sa.VARCHAR(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'email', existing_type=sa.VARCHAR(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'phone_number', existing_type=sa.VARCHAR(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'full_name', existing_type=sa.VARCHAR(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'affiliate_id', existing_type=sa.INTEGER(), nullable=True)
    op.alter_column('pm_affiliate_reference', 'lead_id', existing_type=sa.VARCHAR(), nullable=True)
    op.drop_column('pm_affiliate_account', 'sub_channel')
    op.drop_column('pm_affiliate_account', 'channel')
    op.drop_column('pm_affiliate_account', 'placement')
    op.drop_column('pm_affiliate_account', 'lead_source')
    op.drop_column('pm_affiliate_account', 'utm_term')
    op.drop_column('pm_affiliate_account', 'utm_content')
    op.drop_column('pm_affiliate_account', 'utm_source')
    op.drop_column('pm_affiliate_account', 'utm_medium')
    op.drop_column('pm_affiliate_account', 'utm_campaign')
