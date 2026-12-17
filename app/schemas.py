from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    unit_price: float = Field(gt=0)


class ProductUpdate(ProductCreate):
    pass


class ProductOut(ProductCreate):
    id: int


class StockCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(ge=0)


class StockUpdate(BaseModel):
    quantity: int = Field(ge=0)


class StockOut(BaseModel):
    product_id: int
    quantity: int
    updated_at: str
