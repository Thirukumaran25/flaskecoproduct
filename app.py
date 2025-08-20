from flask import Flask, render_template, redirect, url_for, request, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, SubmitField
from wtforms.validators import DataRequired

# Initialize the Flask application
app = Flask(__name__)

# --- Database Configuration ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SECRET_KEY'] = 'your_super_secret_key' 
db = SQLAlchemy(app)

# --- Flask-Login Configuration ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login' 

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Database Models ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"Product('{self.name}', '{self.price}')"

# --- Forms ---
class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired()])
    price = FloatField('Price', validators=[DataRequired()])
    description = TextAreaField('Description')
    submit = SubmitField('Submit')

# --- Routes for HTML Pages ---

@app.route('/')
def home():
    products = Product.query.all()
    return render_template('index.html', products=products, current_user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Login unsuccessful. Check your username and password.', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        hashed_password = generate_password_hash(password, method='scrypt')
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'warning')
            return redirect(url_for('signup'))
        
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(name=form.name.data, price=form.price.data, description=form.description.data)
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('home'))
    return render_template('add_product.html', form=form)

@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm()
    if form.validate_on_submit():
        product.name = form.name.data
        product.price = form.price.data
        product.description = form.description.data
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('home'))
    elif request.method == 'GET':
        form.name.data = product.name
        form.price.data = product.price
        form.description.data = product.description
    return render_template('edit_product.html', form=form, product=product)

@app.route('/delete_product/<int:product_id>', methods=['POST'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('home'))

@app.route('/cart')
def view_cart():
    return render_template('cart.html')

@app.route('/checkout')
@login_required
def checkout():
    # Placeholder for a real checkout process
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('home'))
    
    session['cart'] = {}
    flash('Checkout successful! Your order has been placed.', 'success')
    return redirect(url_for('home'))

# --- API Endpoints ---

@app.route('/api/cart', methods=['GET'])
def get_cart_api():
    cart = session.get('cart', {})
    cart_items = [item for item in cart.values()]
    total_price = sum(item['price'] * item['quantity'] for item in cart_items)
    return jsonify({
        'items': cart_items,
        'total': round(total_price, 2)
    })

@app.route('/api/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart_api(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    quantity = data.get('quantity', 1)
    if not isinstance(quantity, int) or quantity < 1:
        return jsonify({'error': 'Invalid quantity'}), 400

    cart = session.get('cart', {})
    cart_item = cart.get(str(product.id), {'id': product.id, 'name': product.name, 'price': product.price, 'quantity': 0})
    cart_item['quantity'] += quantity
    cart[str(product.id)] = cart_item
    session['cart'] = cart
    
    return jsonify({
        'message': f'Added {quantity} of {product.name} to cart!',
        'cart': cart
    })

@app.route('/api/remove_from_cart/<int:product_id>', methods=['POST'])
def remove_from_cart_api(product_id):
    cart = session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        session['cart'] = cart
        return jsonify({'message': 'Item removed from cart!', 'cart': cart})
    return jsonify({'error': 'Item not in cart'}), 404



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Product.query.first():
            product1 = Product(name='Laptop', price=1200.00, description='Powerful laptop for all your needs.')
            product2 = Product(name='Mouse', price=25.00, description='Ergonomic wireless mouse.')
            db.session.add(product1)
            db.session.add(product2)
            db.session.commit()
    app.run(debug=True)