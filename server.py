from fastapi import FastAPI, HTTPException, Depends, Query
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dependency import SessionDependency
from models import Advertisement
from crud import add_item, get_item_by_id, delete_item
from schema import CreateAdvertisementRequest, UpdateAdvertisementRequest, validate
from lifespan import lifespan
from errors import HttpError


app = FastAPI(
    title="Advertisements",
    description="Service for advertisements",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/advertisement/{adv_id}", response_model=dict)
async def get_advertisement(
    adv_id: int,
    session: SessionDependency
):
    """Поиск объявлений по id"""
    adv = await get_item_by_id(session, Advertisement, adv_id)
    return adv.dict


@app.post("/advertisement", response_model=dict)
async def create_adv(
    adv_data: CreateAdvertisementRequest,
    session: SessionDependency
):
    """Создание объявлений"""

    adv_dict = adv_data.model_dump(exclude_unset=True)
    adv = Advertisement(**adv_dict)
    
    await add_item(session, adv)
    return adv.dict


@app.get("/advertisement", response_model=dict)
async def search_advertisements(
    title: Optional[str] = None,
    description: Optional[str] = None, 
    owner: Optional[str] = None,
    session: SessionDependency = SessionDependency
):
    """Поиск объявлений по полям: зашоловок, описание и автор"""
    query = select(Advertisement)
    
    if title:
        query = query.where(Advertisement.title.ilike(f"%{title}%"))
    if description:
        query = query.where(Advertisement.description.ilike(f"%{description}%")) 
    if owner:
        query = query.where(Advertisement.owner.ilike(f"%{owner}%"))
    results = await session.scalars(query)
    return {"results": [result.dict for result in results]}



@app.patch("/advertisement/{adv_id}", response_model=dict)
async def update_advertisement(
    adv_id: int,
    adv_data: UpdateAdvertisementRequest,
    session: SessionDependency
):
    """Обновление объявления"""
    adv = await get_item_by_id(session, Advertisement, adv_id)
    
    try:
        validated_data = validate(UpdateAdvertisementRequest, adv_data.model_dump(exclude_unset=True))
    except HttpError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    
    for field, value in validated_data.items():
        setattr(adv, field, value)
    
    await session.commit()
    return adv.dict


@app.delete("/advertisement/{adv_id}")
async def delete_advertisement(
    adv_id: int,
    session: SessionDependency
):
    """Удаление объявления"""
    adv = await get_item_by_id(session, Advertisement, adv_id)
    await delete_item(session, adv)
    return {"message": "Advertisement deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)