from models import Base, Drink, SizeOption, AddOn, DrinkCategory, AddOnType, PricingType, engine, SessionLocal

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Tables created")

def seed():
    session = SessionLocal()
    if session.query(Drink).count() > 0:
        print("Database already populated")
        session.close()
        return

    # ===== Classic drinks =====
    classic_drinks = [
        {"name": "Espresso", "category": DrinkCategory.classic,
         "description": "Double shot (~60g), served in a 300ml cup",
         "sizes": [(300, 2.55)]},
        {"name": "Americano", "category": DrinkCategory.classic,
         "sizes": [(200, 3.40), (300, 4.30), (400, 4.75)]},
        {"name": "Cappuccino", "category": DrinkCategory.classic,
         "sizes": [(200, 4.05), (300, 4.75), (400, 5.15)]},
        {"name": "Nutella Cappuccino", "category": DrinkCategory.classic,
         "sizes": [(300, 5.40), (400, 6.25)]},
        {"name": "Latte", "category": DrinkCategory.classic,
         "sizes": [(200, 4.05), (300, 4.75), (400, 5.15)]},
        {"name": "Raspberry Latte", "category": DrinkCategory.classic,
         "sizes": [(400, 6.50)]},
        {"name": "Flat White", "category": DrinkCategory.classic,
         "sizes": [(200, 4.60), (400, 6.25)]},
        {"name": "Mocha", "category": DrinkCategory.classic,
         "sizes": [(300, 4.75), (400, 6.05)]},
        {"name": "Cocoa", "category": DrinkCategory.classic,
         "sizes": [(200, 3.40), (300, 3.85), (400, 4.75)]},
        {"name": "Hot Chocolate", "category": DrinkCategory.classic,
         "sizes": [(300, 5.15), (400, 5.85)]}
    ]

    for d in classic_drinks:
        drink = Drink(name=d["name"], category=d["category"], description=d.get("description"))
        for vol, price in d["sizes"]:
            drink.sizes.append(SizeOption(volume_ml=vol, price=price))
        session.add(drink)

    # ===== Signature drinks (Raf) =====
    signature_names = [
        "Raspberry-Coconut Raf",
        "Chocolate-Mint Raf",
        "Tiramisu Raf",
        "Nutella Raf",
        "Caramel Gingerbread Raf",
        "Salted Caramel Raf"
    ]
    for name in signature_names:
        drink = Drink(name=name, category=DrinkCategory.signature, description="Signature 400ml")
        drink.sizes.append(SizeOption(volume_ml=400, price=6.50))
        session.add(drink)

    # ===== Add-ons =====
    addons = [
        AddOn(name="Assorted Syrups", type=AddOnType.syrup, pricing_type=PricingType.size_dependent,
              prices_by_volume={"200": 0.75, "300": 1.00, "400": 1.20}),
        AddOn(name="Alternative Milk", type=AddOnType.milk_substitute, pricing_type=PricingType.size_dependent,
              prices_by_volume={"200": 1.55, "300": 1.75, "400": 2.00}),
        AddOn(name="Extra Espresso Shot", type=AddOnType.shot, pricing_type=PricingType.fixed, price=1.45),
        AddOn(name="Whipped Cream", type=AddOnType.topping, pricing_type=PricingType.fixed, price=1.30),
        AddOn(name="Marshmallow", type=AddOnType.topping, pricing_type=PricingType.fixed, price=1.10)
    ]
    session.add_all(addons)

    session.commit()
    session.close()
    print("Database successfully populated with test data")

if __name__ == "__main__":
    init_db()
    seed()