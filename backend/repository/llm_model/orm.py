from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, ForeignKeyConstraint
from sqlalchemy import Index, SmallInteger, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.infrastructure.database.base import Base
from backend.infrastructure.database.mixins import BusinessEntityMixin


class LLMModelORM(BusinessEntityMixin, Base):
    __tablename__ = "pm_llm_model"
    __table_args__ = (
        Index("ix_pm_llm_model_vendor_id", "vendor_id"),
        Index("ix_pm_llm_model_vendor_model", "vendor_id", "model"),
        {"schema": "public"},
    )

    model: Mapped[str] = mapped_column(String(256), nullable=False)
    vendor_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[int | None] = mapped_column(SmallInteger, nullable=False,default=0)
    api_prefix: Mapped[str] = mapped_column(String(256), nullable=False)


class LLMVendorORM(BusinessEntityMixin, Base):
    __tablename__ = "pm_llm_vendor"
    __table_args__ = (
        Index("ix_pm_llm_vendor_vendor", "vendor"),
        {"schema": "public"},
    )

    vendor: Mapped[str] = mapped_column(String(256), nullable=False)
    status: Mapped[int | None] = mapped_column(SmallInteger, nullable=False,default=0)
    url: Mapped[str] = mapped_column(String(512), nullable=False)
    passport: Mapped[str] = mapped_column(String(256), nullable=False)


class ModelRouteORM(BusinessEntityMixin, Base):
    __tablename__ = "pm_model_route"
    __table_args__ = (
        Index("ix_pm_model_route_usage_scene", "usage", "scene"),
        Index("ix_pm_model_route_model_id", "model_id"),
        Index("ix_pm_model_route_fallback_id", "fallback_id"),
        {"schema": "public"},
    )

    model_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    fallback_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    scene: Mapped[str] = mapped_column(String(256), nullable=False)
    usage: Mapped[str] = mapped_column(String(256), nullable=False)
    status: Mapped[int] = mapped_column(SmallInteger, nullable=False)


class ModelRecordORM(BusinessEntityMixin, Base):
    __tablename__ = "pm_model_record"
    __table_args__ = (
        CheckConstraint("input_token >= 0", name="input_token_check"),
        CheckConstraint("total_token >= 0", name="total_token_check"),
        CheckConstraint("output_token >= 0", name="output_token_check"),
        CheckConstraint("delete_flg IN (0, 1)", name="delete_flg_check"),
        UniqueConstraint("tenant_id", "id", name="uq_pm_model_record_tenant_id"),
        Index("ix_pm_model_record_tenant_run", "tenant_id", "run_id"),
        {"schema": "public"},
    )

    node_code: Mapped[str | None] = mapped_column(String(256))
    input_token: Mapped[int | None] = mapped_column(BigInteger)
    total_token: Mapped[int | None] = mapped_column(BigInteger)
    output_token: Mapped[int | None] = mapped_column(BigInteger)
    prompt: Mapped[Any] = mapped_column(JSONB(none_as_null=True), nullable=False)
    response: Mapped[Any] = mapped_column(JSONB(none_as_null=True), nullable=False)
    run_id: Mapped[int | None] = mapped_column(BigInteger)
    scene: Mapped[str] = mapped_column(String(256), nullable=False)
    success_model_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("public.pm_llm_model.id"), nullable=False)


class RouteRecordORM(BusinessEntityMixin, Base):
    __tablename__ = "pm_route_record"
    __table_args__ = (
        CheckConstraint("status IN (0, 1)", name="status_check"),
        CheckConstraint("delete_flg IN (0, 1)", name="delete_flg_check"),
        ForeignKeyConstraint(
            ["tenant_id", "model_record_id"],
            ["public.pm_model_record.tenant_id", "public.pm_model_record.id"],
            name="fk_pm_route_record_model_record",
        ),
        Index("ix_pm_route_record_tenant_model_record", "tenant_id", "model_record_id"),
        {"schema": "public"},
    )

    vendor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("public.pm_llm_vendor.id"), nullable=False)
    model_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("public.pm_llm_model.id"), nullable=False)
    scene: Mapped[str] = mapped_column(String(256), nullable=False)
    status: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    model_record_id: Mapped[int | None] = mapped_column(BigInteger)
