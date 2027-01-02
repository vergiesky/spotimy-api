"""create search history table

Revision ID: c7d20b94e1f6
Revises: a3c81f5d2e47
Create Date: 2027-01-02 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c7d20b94e1f6'
down_revision = 'a3c81f5d2e47'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('search_history',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('query_text', sa.String(length=255), nullable=False),
    sa.Column('searched_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('uq_search_history_user_query', 'search_history', ['user_id', sa.text('lower(query_text)')], unique=True)


def downgrade():
    op.drop_index('uq_search_history_user_query', table_name='search_history')
    op.drop_table('search_history')
