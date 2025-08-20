document.addEventListener('DOMContentLoaded', () => {
    const cartCountEl = document.getElementById('cart-count');
    const flashMessagesEl = document.getElementById('flash-messages');
    
    // Function to update the cart count in the header
    function updateCartCount() {
        fetch('/api/cart')
            .then(response => response.json())
            .then(data => {
                const totalItems = data.items.reduce((sum, item) => sum + item.quantity, 0);
                cartCountEl.textContent = totalItems;
            })
            .catch(error => console.error('Error fetching cart:', error));
    }
    
    // Initial call to update cart count
    updateCartCount();

    // Event listeners for "Add to Cart" buttons
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', () => {
            const productId = button.dataset.productId;
            const quantityInput = document.getElementById(`quantity${productId}`);
            const quantity = parseInt(quantityInput.value, 10);

            fetch(`/api/add_to_cart/${productId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ quantity: quantity })
            })
            .then(response => response.json())
            .then(data => {
                if (data.message) {
                    // Display a success message
                    const alertDiv = document.createElement('div');
                    alertDiv.className = 'alert alert-success';
                    alertDiv.textContent = data.message;
                    flashMessagesEl.appendChild(alertDiv);
                    setTimeout(() => alertDiv.remove(), 3000); // Remove after 3 seconds
                    updateCartCount(); // Update the cart count
                } else if (data.error) {
                    // Display an error message
                    const alertDiv = document.createElement('div');
                    alertDiv.className = 'alert alert-danger';
                    alertDiv.textContent = data.error;
                    flashMessagesEl.appendChild(alertDiv);
                    setTimeout(() => alertDiv.remove(), 3000);
                }
            })
            .catch(error => console.error('Error adding to cart:', error));
        });
    });
});