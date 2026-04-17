import java.util.Optional;

public class CartService {
    private final CartRepository cartRepository;
    private final InventoryClient inventoryClient;

    public CartService(CartRepository cartRepository, InventoryClient inventoryClient) {
        this.cartRepository = cartRepository;
        this.inventoryClient = inventoryClient;
    }

    public Cart addItem(String userId, String sku, int quantity) {
        if (quantity <= 0) throw new IllegalArgumentException("Quantity must be positive");
        Cart cart = cartRepository.findByUserId(userId)
            .orElseGet(() -> new Cart(userId));
        if (!inventoryClient.isAvailable(sku, quantity)) {
            throw new InsufficientStockException(sku, quantity);
        }
        cart.addOrUpdate(sku, quantity);
        return cartRepository.save(cart);
    }

    public void removeItem(String userId, String sku) {
        Cart cart = cartRepository.findByUserId(userId)
            .orElseThrow(() -> new CartNotFoundException(userId));
        cart.remove(sku);
        cartRepository.save(cart);
    }

    public Optional<Cart> getCart(String userId) {
        return cartRepository.findByUserId(userId);
    }
}
