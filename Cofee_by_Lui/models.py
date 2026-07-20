from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import enum

Base = declarative_base()

class DrinkCategory(str, enum.Enum):
    classic = "classic"
    signature = "signature"

class AddOnType(str, enum.Enum):
    syrup = "syrup"
    milk_substitute = "milk_substitute"
    shot = "shot"
    topping = "topping"

class PricingType(str, enum.Enum):
    size_dependent = "size_dependent"
    fixed = "fixed"

class Drink(Base):
    __tablename__ = "drinks"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(SAEnum(DrinkCategory), nullable=False)
    description = Column(String, nullable=True)
    sizes = relationship("SizeOption", back_populates="drink", cascade="all, delete-orphan")

class SizeOption(Base):
    __tablename__ = "size_options"
    id = Column(Integer, primary_key=True, index=True)
    drink_id = Column(Integer, ForeignKey("drinks.id"), nullable=False)
    volume_ml = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)  # Price in euros
    drink = relationship("Drink", back_populates="sizes")

class AddOn(Base):
    __tablename__ = "addons"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(SAEnum(AddOnType), nullable=False)
    pricing_type = Column(SAEnum(PricingType), nullable=False)
    # For size_dependent:  {200: 0.75, 300: 1.0, ...}
    prices_by_volume = Column(JSON, nullable=True)
    # For fixed price add-ons
    price = Column(Float, nullable=True)
# Database setup
engine = create_engine("sqlite:///coffee.db", echo=False)
SessionLocal = sessionmaker(bind=engine)