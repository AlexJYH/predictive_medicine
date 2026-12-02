"""Add model call and provider attempt records.

Revision ID: 44c4d2981bb3
Revises: ff5b84cfb538
Create Date: 2026-11-28 21:55:45.880693
"""

from typing import Sequence, Union

from alembic import op


revision: str = '44c4d2981bb3'
down_revision: Union[str, Sequence[str], None] = 'ff5b84cfb538'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE public.pm_model_record (
            id bigint PRIMARY KEY,
            node_code varchar(256),
            input_token bigint CHECK (input_token >= 0),
            total_token bigint CHECK (total_token >= 0),
            output_token bigint CHECK (output_token >= 0),
            prompt jsonb NOT NULL,
            response jsonb NOT NULL,
            run_id bigint,
            scene varchar(256) NOT NULL,
            success_model_id bigint NOT NULL REFERENCES public.pm_llm_model (id),
            created_by bigint,
            updated_by bigint,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            delete_flg smallint NOT NULL DEFAULT 0 CHECK (delete_flg IN (0, 1)),
            tenant_id bigint NOT NULL,
            CONSTRAINT uq_pm_model_record_tenant_id UNIQUE (tenant_id, id)
        )
    """)
    op.execute("""
        COMMENT ON TABLE public.pm_model_record IS
        '记录成功完成的逻辑模型调用及其输入、响应和用量，用于 Run 追溯'
    """)
    op.create_index(
        "ix_pm_model_record_tenant_run", "pm_model_record",
        ["tenant_id", "run_id"], schema="public",
    )

    op.execute("""
        CREATE TABLE public.pm_route_record (
            id bigint PRIMARY KEY,
            vendor_id bigint NOT NULL REFERENCES public.pm_llm_vendor (id),
            model_id bigint NOT NULL REFERENCES public.pm_llm_model (id),
            scene varchar(256) NOT NULL,
            status smallint NOT NULL CHECK (status IN (0, 1)),
            model_record_id bigint,
            created_by bigint,
            updated_by bigint,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            delete_flg smallint NOT NULL DEFAULT 0 CHECK (delete_flg IN (0, 1)),
            tenant_id bigint NOT NULL,
            CONSTRAINT fk_pm_route_record_model_record
                FOREIGN KEY (tenant_id, model_record_id)
                REFERENCES public.pm_model_record (tenant_id, id)
        )
    """)
    op.execute("COMMENT ON TABLE public.pm_route_record IS '逐次记录供应商模型请求'")
    op.execute("COMMENT ON COLUMN public.pm_route_record.status IS '0 失败，1 成功'")
    op.execute("""
        COMMENT ON COLUMN public.pm_route_record.model_record_id IS
        '该组请求最终成功时指向模型调用记录，整次调用失败时为空'
    """)
    op.create_index(
        "ix_pm_route_record_tenant_model_record", "pm_route_record",
        ["tenant_id", "model_record_id"], schema="public",
    )


def downgrade() -> None:
    op.drop_table("pm_route_record", schema="public")
    op.drop_table("pm_model_record", schema="public")
