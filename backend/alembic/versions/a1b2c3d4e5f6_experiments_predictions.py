"""experiments, experiment_artifacts and predictions tables

Revision ID: a1b2c3d4e5f6
Revises: 72bd58725981
Create Date: 2026-10-09 13:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '72bd58725981'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'experiments',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('experiment_id', sa.String(length=64), nullable=False),
        sa.Column('name', sa.String(length=160), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('design_id', sa.String(length=128), nullable=True),
        sa.Column('dataset_id', sa.String(length=32), nullable=True),
        sa.Column('model_id', sa.String(length=32), nullable=True),
        sa.Column('optimization_run_id', sa.String(length=128), nullable=True),
        sa.Column('simulation_id', sa.String(length=128), nullable=True),
        sa.Column('config', sa.JSON(), nullable=True),
        sa.Column('result', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('source', sa.String(length=32), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_experiments_experiment_id'), 'experiments', ['experiment_id'], unique=True)
    op.create_index(op.f('ix_experiments_status'), 'experiments', ['status'], unique=False)
    op.create_index(op.f('ix_experiments_source'), 'experiments', ['source'], unique=False)

    op.create_table(
        'predictions',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('design_id', sa.String(length=128), nullable=True),
        sa.Column('model_id', sa.String(length=32), nullable=True),
        sa.Column('model_version', sa.String(length=64), nullable=True),
        sa.Column('source', sa.String(length=32), nullable=False),
        sa.Column('features', sa.JSON(), nullable=True),
        sa.Column('predictions', sa.JSON(), nullable=True),
        sa.Column('uncertainty', sa.JSON(), nullable=True),
        sa.Column('warnings', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_predictions_design_id'), 'predictions', ['design_id'], unique=False)
    op.create_index(op.f('ix_predictions_source'), 'predictions', ['source'], unique=False)

    op.create_table(
        'experiment_artifacts',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('experiment_id', sa.String(length=64), nullable=False),
        sa.Column('kind', sa.String(length=32), nullable=False),
        sa.Column('path', sa.String(length=512), nullable=True),
        sa.Column('meta', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['experiment_id'], ['experiments.experiment_id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        op.f('ix_experiment_artifacts_experiment_id'),
        'experiment_artifacts',
        ['experiment_id'],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f('ix_experiment_artifacts_experiment_id'), table_name='experiment_artifacts')
    op.drop_table('experiment_artifacts')
    op.drop_index(op.f('ix_predictions_source'), table_name='predictions')
    op.drop_index(op.f('ix_predictions_design_id'), table_name='predictions')
    op.drop_table('predictions')
    op.drop_index(op.f('ix_experiments_source'), table_name='experiments')
    op.drop_index(op.f('ix_experiments_status'), table_name='experiments')
    op.drop_index(op.f('ix_experiments_experiment_id'), table_name='experiments')
    op.drop_table('experiments')
