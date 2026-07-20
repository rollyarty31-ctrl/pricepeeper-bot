from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from models import engine, SessionLocal, Drink, AddOn, DrinkCategory

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Pydantic schemas
class SizeOptionOut(BaseModel):
    volume_ml: int
    price: float

    class Config:
        orm_mode = True


class DrinkOut(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str] = None
    sizes: List[SizeOptionOut]

    class Config:
        orm_mode = True


class AddOnOut(BaseModel):
    id: int
    name: str
    type: str
    pricing_type: str
    prices_by_volume: Optional[dict] = None
    price: Optional[float] = None

    class Config:
        orm_mode = True


class OrderRequest(BaseModel):
    drink_id: int
    size_ml: int
    addon_ids: List[int] = []


class OrderResponse(BaseModel):
    drink: str
    volume_ml: int
    base_price: float
    addons: List[dict]
    total: float


@app.get("/drinks", response_model=List[DrinkOut])
def get_drinks(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Drink)
    if category:
        query = query.filter(Drink.category == category)
    return query.all()



@app.get("/drinks/{drink_id}", response_model=DrinkOut)
def get_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.query(Drink).filter(Drink.id == drink_id).first()
    if not drink:
        raise HTTPException(status_code=404, detail="Drink not found")
    return drink


@app.get("/addons", response_model=List[AddOnOut])
def get_addons(db: Session = Depends(get_db)):
    return db.query(AddOn).all()


@app.post("/orders", response_model=OrderResponse)
def create_order(order: OrderRequest, db: Session = Depends(get_db)):
    drink = db.query(Drink).filter(Drink.id == order.drink_id).first()
    if not drink:
        raise HTTPException(status_code=404, detail="Drink not found")
    size_option = next((sz for sz in drink.sizes if sz.volume_ml == order.size_ml), None)
    if not size_option:
        raise HTTPException(status_code=400, detail="Invalid size for this drink")

    base_price = size_option.price
    addons_info = []
    total_addon_price = 0.0

    for addon_id in order.addon_ids:
        addon = db.query(AddOn).filter(AddOn.id == addon_id).first()
        if not addon:
            raise HTTPException(status_code=400, detail=f"Addon with id {addon_id} not found")
        if addon.pricing_type == "fixed":
            price = addon.price
        else:
            prices = addon.prices_by_volume
            str_vol = str(order.size_ml)
            if prices and str_vol in prices:
                price = prices[str_vol]
            else:
                raise HTTPException(status_code=400, detail=f"Addon '{addon.name}' not available for {order.size_ml}ml")
        addons_info.append({"name": addon.name, "price": price})
        total_addon_price += price

    total = round(base_price + total_addon_price, 2)
    return OrderResponse(
        drink=drink.name,
        volume_ml=order.size_ml,
        base_price=base_price,
        addons=addons_info,
        total=total
    )
