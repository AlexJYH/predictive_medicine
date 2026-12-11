from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.repository.llm_model.orm import (
    LLMModelORM,
    LLMVendorORM,
    ModelRecordORM,
    ModelRouteORM,
    RouteRecordORM,
)
from backend.repository.llm_model.protocol import LLMModelRepository
from backend.services.llm_model.vendor_model.model.llm_model import (
    LLMModelDTO,
    LLMVendorDTO,
    ModelRecordDTO,
    ModelRouteDTO,
    RouteRecordDTO,
)


class PostgresLLMModelRepository(LLMModelRepository):

    async def create_llm_vendor(self, vendor_dtos: list[LLMVendorDTO], session_factory: AsyncSession) -> None:
        for vendor_dto in vendor_dtos:
            llm_vendor_orm = LLMVendorORM(
                vendor=vendor_dto.vendor,
                url=vendor_dto.url,
                passport=vendor_dto.passport,
                status=vendor_dto.status,
                id=vendor_dto.id,
                created_by=vendor_dto.created_by,
                updated_by=vendor_dto.updated_by,
                updated_at=vendor_dto.updated_at,
                delete_flg=vendor_dto.delete_flg,
                created_at=vendor_dto.created_at,
            )
            session_factory.add(llm_vendor_orm)
        await session_factory.flush()

    async def update_llm_vendor(self, vendor_dtos: list[LLMVendorDTO], session_factory: AsyncSession) -> None:
        vendor_ids = []
        for vendor_dto in vendor_dtos:
            vendor_ids.append(vendor_dto.id)

        statement = select(LLMVendorORM).where(LLMVendorORM.id.in_(vendor_ids), LLMVendorORM.delete_flg == 0)
        result = await session_factory.execute(statement)
        for vendor in result.scalars().all():
            dto = next(dto for dto in vendor_dtos if dto.id == vendor.id)
            vendor.vendor = dto.vendor
            vendor.url = dto.url
            vendor.passport = dto.passport
            vendor.status = dto.status
            vendor.updated_at = dto.updated_at
            vendor.updated_by = dto.updated_by
            vendor.delete_flg = dto.delete_flg

        await session_factory.flush()

    async def delete_llm_vendor(self, vendor_ids: list[int], session_factory: AsyncSession) -> None:
        statement = select(LLMVendorORM).where(LLMVendorORM.id.in_(vendor_ids),LLMVendorORM.delete_flg == 0)
        result = await session_factory.execute(statement)
        for vendor in result.scalars().all():
            vendor.delete_flg = 1

        await session_factory.flush()

    async def search_llm_vendor(self, *, vendor_ids: list[int] | None=None, vendor_names: list[str] | None, session_factory: AsyncSession) -> list[LLMVendorDTO]:
        statement = select(LLMVendorORM).where(LLMVendorORM.delete_flg == 0)
        if vendor_ids:
            statement = statement.where(LLMVendorORM.id.in_(vendor_ids))
        if vendor_names:
            statement = statement.where(LLMVendorORM.vendor.in_(vendor_names))
        result = await session_factory.execute(statement)

        vendor_dtos = []
        for vendor in result.scalars().all():
            dto = LLMVendorDTO.model_validate(vendor, from_attributes=True)
            vendor_dtos.append(dto)

        return vendor_dtos

    async def create_llm_model(self, model_dtos: list[LLMModelDTO], session_factory: AsyncSession) -> None:
        for model_dto in model_dtos:
            session_factory.add(LLMModelORM(**model_dto.model_dump()))
        await session_factory.flush()

    async def update_llm_model(self, model_dtos: list[LLMModelDTO], session_factory: AsyncSession) -> None:
        model_ids = []
        for model_dto in model_dtos:
            model_ids.append(model_dto.id)
        statement = select(LLMModelORM).where(LLMModelORM.id.in_(model_ids),LLMModelORM.delete_flg == 0)
        result = await session_factory.execute(statement)

        for model in result.scalars().all():
            model_dto = next(dto for dto in model_dtos if dto.id == model.id)
            if model_dto:
                model.model = model_dto.model
                model.vendor_id = model_dto.vendor_id
                model.status = model_dto.status
                model.updated_at = model_dto.updated_at
                model.updated_by = model_dto.updated_by
                model.delete_flg = model_dto.delete_flg

        await session_factory.flush()

    async def delete_llm_model(self, model_ids: list[int], session_factory: AsyncSession) -> None:
        statement = select(LLMModelORM).where(LLMModelORM.id.in_(model_ids), LLMModelORM.delete_flg == 0)
        result = await session_factory.execute(statement)
        for model in result.scalars().all():
            model.delete_flg = 1
        await session_factory.flush()

    async def search_llm_model(self, vendor_ids: list[int] | None, models: list[str] | None, model_ids: list[int] | None , session_factory: AsyncSession) -> list[LLMModelDTO]:
        statement = select(LLMModelORM).where(LLMModelORM.delete_flg == 0)
        if vendor_ids:
            statement = statement.where(LLMModelORM.vendor_id.in_(vendor_ids))
        if model_ids:
            statement = statement.where(LLMModelORM.id.in_(model_ids))
        if models:
            statement = statement.where(LLMModelORM.model.in_(models))

        result = await session_factory.execute(statement)
        model_dtos = []
        for model in result.scalars().all():
            dto = LLMModelDTO.model_validate(model, from_attributes=True)
            model_dtos.append(dto)

        return model_dtos

    async def create_model_route(self, route_dtos: list[ModelRouteDTO], session_factory: AsyncSession) -> None:
        for route_dto in route_dtos:
            session_factory.add(ModelRouteORM(
                id=route_dto.id,
                tenant_id=route_dto.tenant_id,
                created_at=route_dto.created_at,
                updated_at=route_dto.updated_at,
                created_by=route_dto.created_by,
                updated_by=route_dto.updated_by,
                delete_flg=route_dto.delete_flg,
                model_id=route_dto.model_id,
                fallback_id=route_dto.fallback_id,
                scene=route_dto.scene,
                usage=route_dto.usage,
                status=route_dto.status,
            ))
        await session_factory.flush()

    async def update_model_route(self, route_dtos: list[ModelRouteDTO], session_factory: AsyncSession) -> None:
        route_ids = [dto.id for dto in route_dtos]
        statement = select(ModelRouteORM).where(ModelRouteORM.id.in_(route_ids), ModelRouteORM.delete_flg == 0)

        result = await session_factory.execute(statement)
        for route in result.scalars().all():
            route_dto = next(dto for dto in route_dtos if dto.id == route.id)
            route.model_id = route_dto.model_id
            route.updated_at = route_dto.updated_at
            route.updated_by = route_dto.updated_by
            route.delete_flg = route_dto.delete_flg
            route.fallback_id = route_dto.fallback_id
            route.scene = route_dto.scene
            route.usage = route_dto.usage
            route.status = route_dto.status

        await session_factory.flush()

    async def delete_model_route(self, route_ids: list[int], session_factory: AsyncSession) -> None:
        statement = select(ModelRouteORM).where(ModelRouteORM.delete_flg == 0, ModelRouteORM.id.in_(route_ids))
        result = await session_factory.execute(statement)
        for route in result.scalars().all():
            route.delete_flg = 1

        await session_factory.flush()

    async def search_model_route(self, model_ids: list[int] | None, fallback_ids: list[int] | None,scene_list: list[str] | None, usage_list: list[str] | None, session_factory: AsyncSession) -> list[ModelRouteDTO]:
        statement = select(ModelRouteORM).where(ModelRouteORM.delete_flg == 0)
        if model_ids:
            statement = statement.where(ModelRouteORM.model_id.in_(model_ids))
        if fallback_ids:
            statement = statement.where(ModelRouteORM.fallback_id.in_(fallback_ids))
        if scene_list:
            statement = statement.where(ModelRouteORM.scene.in_(scene_list))
        if usage_list:
            statement = statement.where(ModelRouteORM.usage.in_(usage_list))

        result = await session_factory.execute(statement)
        model_routes = []
        for route in result.scalars().all():
            dto = ModelRouteDTO.model_validate(route, from_attributes=True)
            model_routes.append(dto)

        return model_routes

    async def create_model_record(
        self, record_dtos: list[ModelRecordDTO], session_factory: AsyncSession
    ) -> None:
        session_factory.add_all([
            ModelRecordORM(
                id=dto.id,
                node_code=dto.node_code,
                input_token=dto.input_token,
                total_token=dto.total_token,
                output_token=dto.output_token,
                prompt=dto.prompt,
                response=dto.response,
                run_id=dto.run_id,
                scene=dto.scene,
                success_model_id=dto.success_model_id,
            )
            for dto in record_dtos
        ])
        await session_factory.flush()

    async def update_model_record(
        self, record_dtos: list[ModelRecordDTO], session_factory: AsyncSession
    ) -> None:
        if not record_dtos:
            return
        records_by_id = {dto.id: dto for dto in record_dtos}
        statement = select(ModelRecordORM).where(ModelRecordORM.id.in_(records_by_id))
        result = await session_factory.execute(statement)
        for record in result.scalars():
            dto = records_by_id[record.id]
            record.node_code = dto.node_code
            record.input_token = dto.input_token
            record.total_token = dto.total_token
            record.output_token = dto.output_token
            record.prompt = dto.prompt
            record.response = dto.response
            record.run_id = dto.run_id
            record.scene = dto.scene
            record.success_model_id = dto.success_model_id
        await session_factory.flush()

    async def delete_model_record(
        self, record_ids: list[int], session_factory: AsyncSession
    ) -> None:
        if not record_ids:
            return
        statement = select(ModelRecordORM).where(ModelRecordORM.id.in_(record_ids))
        result = await session_factory.execute(statement)
        for record in result.scalars():
            record.delete_flg = 1
        await session_factory.flush()

    async def search_model_record(
        self,
        session_factory: AsyncSession,
        *,
        record_ids: list[int] | None = None,
        run_ids: list[int] | None = None,
    ) -> list[ModelRecordDTO]:
        statement = select(ModelRecordORM)
        if record_ids is not None:
            statement = statement.where(ModelRecordORM.id.in_(record_ids))
        if run_ids is not None:
            statement = statement.where(ModelRecordORM.run_id.in_(run_ids))
        result = await session_factory.execute(
            statement.order_by(ModelRecordORM.created_at, ModelRecordORM.id)
        )
        return [ModelRecordDTO.model_validate(record, from_attributes=True) for record in result.scalars()]

    async def create_route_record(
        self, record_dtos: list[RouteRecordDTO], session_factory: AsyncSession
    ) -> None:
        session_factory.add_all([
            RouteRecordORM(
                id=dto.id,
                vendor_id=dto.vendor_id,
                model_id=dto.model_id,
                scene=dto.scene,
                status=dto.status,
                model_record_id=dto.model_record_id,
            )
            for dto in record_dtos
        ])
        await session_factory.flush()

    async def update_route_record(
        self, record_dtos: list[RouteRecordDTO], session_factory: AsyncSession
    ) -> None:
        if not record_dtos:
            return
        records_by_id = {dto.id: dto for dto in record_dtos}
        statement = select(RouteRecordORM).where(RouteRecordORM.id.in_(records_by_id))
        result = await session_factory.execute(statement)
        for record in result.scalars():
            dto = records_by_id[record.id]
            record.vendor_id = dto.vendor_id
            record.model_id = dto.model_id
            record.scene = dto.scene
            record.status = dto.status
            record.model_record_id = dto.model_record_id
        await session_factory.flush()

    async def delete_route_record(
        self, record_ids: list[int], session_factory: AsyncSession
    ) -> None:
        if not record_ids:
            return
        statement = select(RouteRecordORM).where(RouteRecordORM.id.in_(record_ids))
        result = await session_factory.execute(statement)
        for record in result.scalars():
            record.delete_flg = 1
        await session_factory.flush()

    async def search_route_record(
        self,
        session_factory: AsyncSession,
        *,
        record_ids: list[int] | None = None,
        model_record_ids: list[int] | None = None,
    ) -> list[RouteRecordDTO]:
        statement = select(RouteRecordORM)
        if record_ids is not None:
            statement = statement.where(RouteRecordORM.id.in_(record_ids))
        if model_record_ids is not None:
            statement = statement.where(RouteRecordORM.model_record_id.in_(model_record_ids))
        result = await session_factory.execute(
            statement.order_by(RouteRecordORM.created_at, RouteRecordORM.id)
        )
        return [RouteRecordDTO.model_validate(record, from_attributes=True) for record in result.scalars()]
