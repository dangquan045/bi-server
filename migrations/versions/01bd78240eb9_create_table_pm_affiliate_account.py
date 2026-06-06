"""create-table-pm_affiliate_account

Revision ID: 01bd78240eb9
Revises: 
Create Date: 2022-09-26 14:19:56.434819

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = '01bd78240eb9'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('pm_affiliate_account',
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
        sa.Column('date_issued', sa.Date(), nullable=True),
        sa.Column('place_issued', sa.String(), nullable=True),
        sa.Column('bank_account_no', sa.String(), nullable=True),
        sa.Column('bank_account_name', sa.String(), nullable=True),
        sa.Column('bank_account_branch', sa.String(), nullable=True),
        sa.Column('note_for_commission_term', sa.String(), nullable=True),
        sa.Column('crm_account_id', sa.String(), nullable=True),
        sa.Column('contract_type', sa.String(), nullable=True),
        sa.Column('contract_date', sa.Date(), nullable=True),
        sa.Column('bank_name', sa.String(), nullable=True),
        sa.Column('affiliate_discount_code', sa.String(), nullable=True),
        sa.Column('id_image_1', sa.String(), nullable=True),
        sa.Column('id_image_2', sa.String(), nullable=True),
        sa.Column('job_title', sa.String(), nullable=True),
        
        sa.PrimaryKeyConstraint('affiliate_id')
    )


def downgrade() -> None:
    op.drop_table('pm_affiliate_account')
