"""Retain catalog observations and invalidate only public catalog snapshots."""
from alembic import op
import sqlalchemy as sa

revision='bc12dc260002'
down_revision='aa12dc260001'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('discovery_batches',sa.Column('version',sa.String(80),primary_key=True),
                    sa.Column('digest',sa.String(64),nullable=False),sa.Column('active',sa.Boolean(),nullable=False),
                    sa.Column('records',sa.JSON(),nullable=False))
    op.add_column('games',sa.Column('discovery_base',sa.JSON(),nullable=True))
    # The additive importer made these IDs. Historical UCSD date overlays belong to their original rows.
    op.execute("""INSERT INTO discovery_batches(version,digest,active,records)
        SELECT store_record->>'batch',store_record->>'digest',bool_or(listed),
               jsonb_agg(store_record::jsonb - ARRAY['batch','digest','added_at'])
        FROM games WHERE store_record->>'digest' IS NOT NULL GROUP BY 1,2""")
    op.execute("""UPDATE games SET discovery_base=json_build_object('listed',false,'record',null,
        'title',title,'genres',genres,'tags',ARRAY(SELECT t.name FROM tags t JOIN game_tags gt ON gt.tag_id=t.id
        WHERE gt.game_id=games.id ORDER BY t.name),'added_at',store_record->>'added_at')
        WHERE store_record->>'digest' IS NOT NULL""")
    op.create_table('discovery_revision',sa.Column('id',sa.Integer(),primary_key=True,autoincrement=False),
                    sa.Column('revision',sa.Integer(),nullable=False))
    op.execute('INSERT INTO discovery_revision VALUES (1,1)')
    op.execute("""CREATE FUNCTION discovery_catalog_changed() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN UPDATE discovery_revision SET revision=revision+1 WHERE id=1; RETURN NULL; END $$""")
    for table in ('games','tags','game_tags'):
        op.execute(f'CREATE TRIGGER discovery_changed AFTER INSERT OR UPDATE OR DELETE OR TRUNCATE ON {table} FOR EACH STATEMENT EXECUTE FUNCTION discovery_catalog_changed()')


def downgrade():
    for table in ('games','tags','game_tags'):
        op.execute(f'DROP TRIGGER discovery_changed ON {table}')
    op.execute('DROP FUNCTION discovery_catalog_changed()')
    op.drop_table('discovery_revision')
    op.drop_column('games','discovery_base')
    op.drop_table('discovery_batches')
