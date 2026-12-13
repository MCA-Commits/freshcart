function expiryInDays(days) {
  const date = new Date();
  date.setHours(0, 0, 0, 0);
  date.setDate(date.getDate() + days);
  return date;
}

const products = [
  ["FC-FRU-FUJ-001", "Fuji Apples", "Fruits", 180, 32, "Crisp, naturally sweet Fuji apples.", "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85"],
  ["FRU-APL-001", "Honeycrisp Apples", "Fruits", 349, 18, "Crisp, sweet apples sold by the bag.", "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85", 6],
  ["FC-FRU-BAN-002", "Organic Bananas", "Fruits", 60, 0, "Ripe organic bananas with a creamy texture.", "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85"],
  ["FC-FRU-STR-003", "Strawberries", "Fruits", 120, 18, "Juicy, bright-red strawberries.", "https://images.unsplash.com/photo-1464965911861-746a04b4bca6?auto=format&fit=crop&w=900&q=85"],
  ["VEG-SPN-002", "Baby Spinach", "Vegetables", 35, 4, "Tender pre-washed baby spinach leaves.", "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=900&q=85", 8, 12],
  ["FC-VEG-TOM-002", "Heirloom Tomatoes", "Vegetables", 80, 11, "Ripe heirloom tomatoes with garden-fresh flavour.", "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=900&q=85"],
  ["FC-VEG-AVO-003", "Avocados", "Vegetables", 70, 20, "Creamy Hass avocados, ready for toast or salads.", "https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?auto=format&fit=crop&w=900&q=85"],
  ["DAI-MLK-003", "Whole Milk", "Dairy", 68, 2, "Fresh whole milk, gently pasteurised.", "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=85", 6, 5],
  ["FC-DAI-YOG-002", "Greek Yogurt", "Dairy", 90, 12, "Thick and creamy plain Greek yogurt.", "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=85"],
  ["FC-DAI-CHED-003", "Farmhouse Cheddar", "Dairy", 220, 0, "Mature farmhouse cheddar with a full-bodied flavour.", "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=900&q=85"],
  ["BAK-BRD-004", "Sourdough Bread", "Bakery", 180, 0, "Small-batch sourdough loaf with a crisp crust.", "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85", 3, 3],
  ["FC-BAK-CRO-002", "Butter Croissants", "Bakery", 120, 14, "Golden, flaky all-butter croissants.", "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85"],
  ["PAN-RCE-005", "Jasmine Rice", "Pantry", 90, 24, "Fragrant long-grain jasmine rice.", "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=85", 6],
  ["FC-BEV-OJ-001", "Cold-Pressed Orange Juice", "Beverages", 120, 9, "Cold-pressed orange juice with no added sugar.", "https://images.unsplash.com/photo-1600271886742-f049cd451bba?auto=format&fit=crop&w=900&q=85"],
  ["FC-BEV-WATER-002", "Sparkling Water", "Beverages", 40, 36, "Lightly sparkling mineral water.", "https://images.unsplash.com/photo-1606168094336-48f2057b4c85?auto=format&fit=crop&w=900&q=85"],
  ["FC-SNK-CHIPS-001", "Sea Salt Potato Chips", "Snacks", 30, 22, "Crunchy kettle-cooked potato chips.", "https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=900&q=85"],
  ["FC-SNK-NUTS-002", "Mixed Nuts", "Snacks", 180, 7, "A wholesome blend of roasted almonds, cashews, and pecans.", "https://images.unsplash.com/photo-1536591375667-f41c6999a68f?auto=format&fit=crop&w=900&q=85"],
];

const sampleProducts = products.map(
  ([sku, productName, category, price, stock, description, image, lowStockThreshold = 5, expiryDays], index) => {
    const expiryDate = expiryDays ? expiryInDays(expiryDays) : null;
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return {
      _id: `demo-${sku}`,
      sku,
      productName,
      category,
      price,
      stock,
      description,
      image,
      lowStockThreshold,
      expiryDate,
      isActive: true,
      isAvailable: stock > 0 && (!expiryDate || expiryDate >= today),
      createdAt: new Date(Date.now() - index * 60000).toISOString(),
    };
  },
);

function getDemoProducts(params = {}) {
  const searchTerm = String(params.q || params.search || "").trim().toLowerCase();

  const matches = sampleProducts.filter((product) => {
    if (
      searchTerm &&
      !product.productName.toLowerCase().includes(searchTerm) &&
      !product.category.toLowerCase().includes(searchTerm)
    ) {
      return false;
    }

    if (
      params.category &&
      product.category.toLowerCase() !== String(params.category).toLowerCase()
    ) {
      return false;
    }

    if (params.minPrice !== undefined && product.price < Number(params.minPrice)) return false;
    if (params.maxPrice !== undefined && product.price > Number(params.maxPrice)) return false;
    if (params.availability === "available" && !product.isAvailable) return false;
    if (params.availability === "unavailable" && product.isAvailable) return false;
    return true;
  });

  const comparators = {
    "price-asc": (first, second) => first.price - second.price,
    "price-desc": (first, second) => second.price - first.price,
    "name-asc": (first, second) => first.productName.localeCompare(second.productName),
    "name-desc": (first, second) => second.productName.localeCompare(first.productName),
    latest: (first, second) => new Date(second.createdAt) - new Date(first.createdAt),
  };

  return matches.sort(comparators[params.sort] || comparators.latest);
}

function getDemoProduct(id) {
  return sampleProducts.find((product) => product._id === id) || null;
}

export { getDemoProduct, getDemoProducts };
