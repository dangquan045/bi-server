"""Added global config table

Revision ID: 194dfd4f7c22
Revises: d214ad11b79b
Create Date: 2023-05-08 11:34:00.733439

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '194dfd4f7c22'
down_revision = 'd214ad11b79b'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('elsa_global_config',
        sa.Column('id', sa.String(), primary_key = True),
        sa.Column('key_name', sa.String(), nullable=False),
        sa.Column('value', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    op.drop_table('elsa_global_config')
