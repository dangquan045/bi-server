"""add_table_pm_affiliate_account_th

Revision ID: 90b0a2201484
Revises: 2cc5730ddfef
Create Date: 2023-02-27 14:00:03.240537

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '90b0a2201484'
down_revision = '2cc5730ddfef'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('pm_affiliate_account_th',
        sa.Column('affiliate_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('full_name', sa.String(), nullable=True),
        sa.Column('account', sa.String(), nullable=True),
        sa.Column('email', sa.String(), nullable=True),
        sa.Column('phone', sa.String(), nullable=True),
        sa.Column('landing_page_link', sa.Text(), nullable=True),
        sa.Column('tax_code', sa.String(), nullable=True),
        sa.Column('id_code', sa.String(), nullable=True),
        sa.Column('id_image_1', sa.String(), nullable=True),
        sa.Column('id_image_2', sa.String(), nullable=True),
        sa.Column('date_issued', sa.Date(), nullable=True),
        sa.Column('place_issued', sa.String(), nullable=True),
        sa.Column('bank_name', sa.String(), nullable=True),
        sa.Column('bank_account_no', sa.String(), nullable=True),
        sa.Column('bank_account_name', sa.String(), nullable=True),
        sa.Column('bank_account_branch', sa.String(), nullable=True),
        sa.Column('note_for_commission_term', sa.String(), nullable=True),
        sa.Column('crm_account_id', sa.String(), nullable=True),
        sa.Column('contract_type', sa.String(), nullable=True),
        sa.Column('contract_date', sa.Date(), nullable=True),
        sa.Column('affiliate_discount_code', sa.String(), nullable=True),
        sa.Column('job_title', sa.String(), nullable=True),
        sa.Column('affiliate_team_id', sa.String(), nullable=True),
        sa.Column('utm_campaign', sa.String(), nullable=True),
        sa.Column('utm_medium', sa.String(), nullable=True),
        sa.Column('utm_source', sa.String(), nullable=True),
        sa.Column('utm_content', sa.String(), nullable=True),
        sa.Column('utm_term', sa.String(), nullable=True),
        sa.Column('lead_source', sa.String(), nullable=True),
        sa.Column('placement', sa.String(), nullable=True),
        sa.Column('channel', sa.String(), nullable=True),
        sa.Column('sub_channel', sa.String(), nullable=True),
        sa.Column('country', sa.String(), server_default='th', nullable=False),
        sa.PrimaryKeyConstraint('affiliate_id')
    )


def downgrade() -> None:
    op.drop_table('pm_affiliate_account_th')
