"""add stripe billing and domain verification fields

Revision ID: c6d7e8f9a0b1
Revises: b5c6d7e8f9a0
Create Date: 2026-12-22 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c6d7e8f9a0b1'
down_revision: Union[str, None] = 'b5c6d7e8f9a0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('sistema_config', sa.Column('stripe_secret_key', sa.Text(), nullable=True))
    op.add_column('sistema_config', sa.Column('stripe_publishable_key', sa.String(length=255), nullable=True))
    op.add_column('sistema_config', sa.Column('stripe_webhook_secret', sa.Text(), nullable=True))

    op.add_column('planos', sa.Column('stripe_price_id_mensal', sa.String(length=120), nullable=True))
    op.add_column('planos', sa.Column('stripe_price_id_anual', sa.String(length=120), nullable=True))

    op.add_column('empresas', sa.Column('stripe_customer_id', sa.String(length=120), nullable=True))
    op.add_column('empresas', sa.Column('stripe_subscription_id', sa.String(length=120), nullable=True))
    op.add_column('empresas', sa.Column('stripe_subscription_status', sa.String(length=40), nullable=True))
    op.add_column('empresas', sa.Column('plano_ciclo', sa.String(length=20), nullable=True))
    op.add_column('empresas', sa.Column('plano_renovacao_em', sa.DateTime(timezone=True), nullable=True))
    op.add_column('empresas', sa.Column('dominio_verificado', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('empresas', sa.Column('dominio_verificado_em', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column('empresas', 'dominio_verificado_em')
    op.drop_column('empresas', 'dominio_verificado')
    op.drop_column('empresas', 'plano_renovacao_em')
    op.drop_column('empresas', 'plano_ciclo')
    op.drop_column('empresas', 'stripe_subscription_status')
    op.drop_column('empresas', 'stripe_subscription_id')
    op.drop_column('empresas', 'stripe_customer_id')

    op.drop_column('planos', 'stripe_price_id_anual')
    op.drop_column('planos', 'stripe_price_id_mensal')

    op.drop_column('sistema_config', 'stripe_webhook_secret')
    op.drop_column('sistema_config', 'stripe_publishable_key')
    op.drop_column('sistema_config', 'stripe_secret_key')
