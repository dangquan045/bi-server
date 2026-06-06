"""add_table_pm_affiliate_reference_th

Revision ID: e8237c28604e
Revises: 90b0a2201484
Create Date: 2023-02-27 14:05:13.594109

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'e8237c28604e'
down_revision = '90b0a2201484'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('pm_affiliate_reference_th',
        sa.Column('lead_id', sa.String(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.Column('affiliate_id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(), nullable=False),
        sa.Column('phone_number', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('package', sa.String(), nullable=False),
        sa.Column('amount', sa.Integer(), nullable=False),
        sa.Column('other_data', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('lead_source', sa.String(), nullable=True),
        sa.Column('utm_source', sa.String(), nullable=True),
        sa.Column('utm_medium', sa.String(), nullable=True),
        sa.Column('utm_campaign', sa.String(), nullable=True),
        sa.Column('utm_content', sa.String(), nullable=True),
        sa.Column('utm_term', sa.String(), nullable=True),
        sa.Column('discount_code', sa.String(), nullable=True),
        sa.Column('discount_code_selling_price', sa.String(), nullable=True),
        sa.Column('deal_id', sa.String(), nullable=True),
        sa.Column('deal_amount', sa.Float(), nullable=True),
        sa.Column('deal_package', sa.String(), nullable=True),
        sa.Column('deal_total_e3', sa.Integer(), nullable=True),
        sa.Column('deal_owner', sa.String(), nullable=True),
        sa.Column('deal_stage', sa.String(), nullable=True),
        sa.Column('deal_closing_date', sa.Date(), nullable=True),
        sa.Column('deal_created_time_c3', sa.DateTime(), nullable=True),
        sa.Column('lead_payout_date', sa.Date(), nullable=True),
        sa.Column('lead_payout_status', sa.String(), nullable=True),
        sa.ForeignKeyConstraint(['affiliate_id'], ['pm_affiliate_account_th.affiliate_id'], ),
        sa.PrimaryKeyConstraint('lead_id')
    )


def downgrade() -> None:
    op.drop_table('pm_affiliate_reference_th')
