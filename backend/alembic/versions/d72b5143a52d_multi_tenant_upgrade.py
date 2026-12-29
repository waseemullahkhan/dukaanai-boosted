"""multi_tenant_upgrade

Revision ID: d72b5143a52d
Revises: 
Create Date: 2026-12-28 11:23:32.893686

"""
from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import text


# revision identifiers, used by Alembic.
revision: str = 'd72b5143a52d'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

child_tables = [
    "products", 
    "customers", 
    "profit_scenarios", 
    "campaigns", 
    "activity_logs", 
    "agent_tasks", 
    "revenue_snapshots"
]

def upgrade() -> None:
    # 1. Add business_id to business_profiles (nullable initially)
    with op.batch_alter_table('business_profiles', schema=None) as batch_op:
        batch_op.add_column(sa.Column('business_id', sa.String(length=48), nullable=True))
    
    # 2. Backfill business_profiles
    connection = op.get_bind()
    res = connection.execute(text("SELECT id FROM business_profiles"))
    profiles = res.fetchall()
    
    # Generate mapping and update
    profile_mapping = {}
    for profile in profiles:
        b_id = f"biz_{uuid.uuid4().hex}"
        profile_mapping[profile[0]] = b_id
        connection.execute(
            text("UPDATE business_profiles SET business_id = :b_id WHERE id = :id"),
            {"b_id": b_id, "id": profile[0]}
        )
        
    # Validation: Ensure we actually have exactly 1 profile (as per existing data), 
    # but the script supports any number as long as there is at least 1.
    if not profiles:
        default_business_id = f"biz_{uuid.uuid4().hex}"
    else:
        default_business_id = profile_mapping[profiles[0][0]]

    # 3. Make business_id NOT NULL and UNIQUE on business_profiles
    with op.batch_alter_table('business_profiles', schema=None) as batch_op:
        batch_op.alter_column('business_id', existing_type=sa.String(length=48), nullable=False)
        batch_op.create_index(batch_op.f('ix_business_profiles_business_id'), ['business_id'], unique=True)
        # Note: SQLite batch mode handles the alter table recreation

    # 4. Create user_business_memberships table
    op.create_table('user_business_memberships',
        sa.Column('id', sa.String(length=48), nullable=False),
        sa.Column('firebase_uid', sa.String(length=128), nullable=False),
        sa.Column('business_id', sa.String(length=48), nullable=False),
        sa.Column('role', sa.String(length=40), nullable=False),
        sa.Column('status', sa.String(length=40), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['business_id'], ['business_profiles.business_id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('firebase_uid', 'business_id', name='uq_user_business')
    )
    with op.batch_alter_table('user_business_memberships', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_user_business_memberships_business_id'), ['business_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_user_business_memberships_firebase_uid'), ['firebase_uid'], unique=False)

    # 5 & 6. Add nullable business_id to child tables and backfill
    for table in child_tables:
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.add_column(sa.Column('business_id', sa.String(length=48), nullable=True))
        
        # Backfill all existing records to the default business profile
        connection.execute(
            text(f"UPDATE {table} SET business_id = :b_id"),
            {"b_id": default_business_id}
        )
        
        # Validate that no records remain unassigned
        unassigned = connection.execute(text(f"SELECT COUNT(*) FROM {table} WHERE business_id IS NULL")).scalar()
        if unassigned > 0:
            raise ValueError(f"Migration validation failed: {unassigned} records in {table} remain unassigned.")
            
        # 7. Add NOT NULL constraint and foreign key and index
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.alter_column('business_id', existing_type=sa.String(length=48), nullable=False)
            batch_op.create_index(batch_op.f(f'ix_{table}_business_id'), ['business_id'], unique=False)
            batch_op.create_foreign_key(f'fk_{table}_business_id', 'business_profiles', ['business_id'], ['business_id'])


def downgrade() -> None:
    # Reverse child tables
    for table in reversed(child_tables):
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.drop_constraint(f'fk_{table}_business_id', type_='foreignkey')
            batch_op.drop_index(batch_op.f(f'ix_{table}_business_id'))
            batch_op.drop_column('business_id')

    # Reverse memberships
    with op.batch_alter_table('user_business_memberships', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_user_business_memberships_firebase_uid'))
        batch_op.drop_index(batch_op.f('ix_user_business_memberships_business_id'))
    op.drop_table('user_business_memberships')

    # Reverse business_profiles
    with op.batch_alter_table('business_profiles', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_business_profiles_business_id'))
        batch_op.drop_column('business_id')

