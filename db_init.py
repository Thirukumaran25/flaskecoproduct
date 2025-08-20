

from app import app, db, Product, User


with app.app_context():
    db.create_all()
    print("Database tables created successfully!")

    
    if not Product.query.first():
        product1 = Product(name='Laptop', price=1200.00, description='A powerful laptop for all your needs.')
        product2 = Product(name='Mouse', price=25.00, description='An ergonomic wireless mouse.')
        db.session.add(product1)
        db.session.add(product2)
        db.session.commit()
        print("Initial products added!")