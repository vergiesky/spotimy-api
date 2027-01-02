"""make user email nullable

Revision ID: a3c81f5d2e47
Revises: f49ea22b9f08
Create Date: 2027-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a3c81f5d2e47'
down_revision = 'f49ea22b9f08'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('email',
               existing_type=sa.String(length=255),
               nullable=True)


def downgrade():
    # Gagal jika sudah ada user tanpa email
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('email',
               existing_type=sa.String(length=255),
               nullable=False)
