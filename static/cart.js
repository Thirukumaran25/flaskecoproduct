document.addEventListener('DOMContentLoaded', () => {
    const cartContainer = document.getElementById('cart-container');

    function renderCart() {
        fetch('/api/cart')
            .then(response => response.json())
            .then(data => {
                cartContainer.innerHTML = ''; 
                
                if (data.items.length === 0) {
                    cartContainer.innerHTML = '<p>Your cart is empty.</p>';
                    return;
                }

                let cartHTML = '<ul>';
                data.items.forEach(item => {
                    cartHTML += `
                        <li>
                            <h3>${item.name}</h3>
                            <p>Price: $${item.price.toFixed(2)}</p>
                            <p>Quantity: ${item.quantity}</p>
                            <p>Subtotal: $${(item.price * item.quantity).toFixed(2)}</p>
                            <button class="remove-from-cart-btn" data-product-id="${item.id}">Remove</button>
                        </li>
                    `;
                });
                cartHTML += '</ul>';
                cartHTML += `<h3>Total Price: $${data.total.toFixed(2)}</h3>`;
                cartHTML += `<p><a href="/checkout">Proceed to Checkout</a></p>`;
                
                cartContainer.innerHTML = cartHTML;
            })
            .then(() => {
                document.querySelectorAll('.remove-from-cart-btn').forEach(button => {
                    button.addEventListener('click', () => {
                        const productId = button.dataset.productId;
                        fetch(`/api/remove_from_cart/${productId}`, {
                            method: 'POST'
                        })
                        .then(response => response.json())
                        .then(data => {
                            renderCart();
                        })
                        .catch(error => console.error('Error removing from cart:', error));
                    });
                });
            })
            .catch(error => console.error('Error fetching cart:', error));
    }

    renderCart();
});