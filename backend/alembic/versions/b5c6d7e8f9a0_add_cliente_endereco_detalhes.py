"""add cliente endereco detalhes (numero, complemento, bairro)

Revision ID: b5c6d7e8f9a0
Revises: a4b5c6d7e8f9
Create Date: 2026-12-01 14:25:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b5c6d7e8f9a0'
down_revision: Union[str, None] = 'a4b5c6d7e8f9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('clientes', sa.Column('numero', sa.String(length=20), nullable=True))
    op.add_column('clientes', sa.Column('complemento', sa.String(length=150), nullable=True))
    op.add_column('clientes', sa.Column('bairro', sa.String(length=100), nullable=True))


def downgrade() -> None:
    op.drop_column('clientes', 'bairro')
    op.drop_column('clientes', 'complemento')
    op.drop_column('clientes', 'numero')
