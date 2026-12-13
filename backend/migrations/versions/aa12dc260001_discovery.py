"""Add reversible product catalog metadata without changing research inputs."""
from alembic import op
import sqlalchemy as sa

revision = 'aa12dc260001'
down_revision = '49656c99f9e2'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('games', sa.Column('store_record', sa.JSON(), nullable=True))
    op.add_column('games', sa.Column('listed', sa.Boolean(), nullable=False, server_default='true'))


def downgrade():
    op.drop_column('games', 'listed')
    op.drop_column('games', 'store_record')
