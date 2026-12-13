function expiryInDays(days) {
  const date = new Date();
  date.setHours(0, 0, 0, 0);
  date.setDate(date.getDate() + days);
  return date;
}

const products = [
  { sku: "FC-FRU-FUJ-001", productName: "Alphonso Mangoes", category: "Fruits", price: 180, stock: 32, unit: "1 kg", description: "Sweet, juicy Alphonso mangoes from Ratnagiri.", image: "https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=900&q=85" },
  { sku: "FRU-APL-001", productName: "Kashmiri Apples", category: "Fruits", price: 220, stock: 18, lowStockThreshold: 6, unit: "1 kg", description: "Crisp, naturally sweet apples grown in Kashmir.", image: "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-FRU-BAN-002", productName: "Robusta Bananas", category: "Fruits", price: 60, stock: 0, unit: "1 dozen", description: "Fresh Robusta bananas, a popular everyday Indian fruit.", image: "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-FRU-STR-003", productName: "Nagpur Oranges", category: "Fruits", price: 80, stock: 18, unit: "1 kg", description: "Juicy Nagpur oranges with a bright, sweet flavour.", image: "https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=900&q=85" },
  { sku: "VEG-SPN-002", productName: "Palak (Spinach)", category: "Vegetables", price: 35, stock: 4, lowStockThreshold: 8, expiryDays: 12, unit: "1 bunch", description: "Fresh Indian spinach leaves for dals, curries, and saag.", image: "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-VEG-TOM-002", productName: "Farm Fresh Tomatoes", category: "Vegetables", price: 40, stock: 11, unit: "1 kg", description: "Ripe tomatoes selected for everyday Indian cooking.", image: "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-VEG-AVO-003", productName: "Fresh Potatoes", category: "Vegetables", price: 30, stock: 20, unit: "1 kg", description: "Everyday potatoes for curries, parathas, and snacks.", image: "https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=900&q=85" },
  { sku: "DAI-MLK-003", productName: "Toned Milk", category: "Dairy", price: 68, stock: 2, lowStockThreshold: 6, expiryDays: 5, unit: "1 litre", description: "Fresh pasteurised toned milk for tea, coffee, and daily use.", image: "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-DAI-YOG-002", productName: "Fresh Curd", category: "Dairy", price: 45, stock: 12, unit: "500 g", description: "Creamy set curd, a staple for meals and refreshments.", image: "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-DAI-CHED-003", productName: "Fresh Paneer", category: "Dairy", price: 90, stock: 0, unit: "200 g", description: "Soft fresh paneer for curries, tikka, and home cooking.", image: "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=900&q=85" },
  { sku: "BAK-BRD-004", productName: "Whole Wheat Bread", category: "Bakery", price: 55, stock: 0, lowStockThreshold: 3, expiryDays: 3, unit: "400 g loaf", description: "Soft whole wheat bread baked for everyday sandwiches and toast.", image: "https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-BAK-CRO-002", productName: "Fresh Pav", category: "Bakery", price: 35, stock: 14, unit: "6 pieces", description: "Soft Mumbai-style pav, baked fresh for snacks and meals.", image: "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-BAK-RAGI-003", productName: "Ragi Cookies", category: "Bakery", price: 70, stock: 10, unit: "200 g", description: "Crisp, oven-baked ragi cookies made with finger millet.", image: "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&w=900&q=85" },
  { sku: "PAN-RCE-005", productName: "Basmati Rice", category: "Pantry", price: 90, stock: 24, lowStockThreshold: 6, unit: "1 kg", description: "Aromatic Indian basmati rice with long, fluffy grains.", image: "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-BEV-OJ-001", productName: "Tender Coconut Water", category: "Beverages", price: 60, stock: 9, unit: "200 ml", description: "Refreshing tender coconut water, a natural Indian favourite.", image: "https://images.unsplash.com/photo-1534353473418-4cfa6c56fd38?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-BEV-WATER-002", productName: "Masala Chai Tea", category: "Beverages", price: 180, stock: 36, unit: "250 g", description: "A fragrant blend of tea leaves and Indian chai spices.", image: "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-SNK-CHIPS-001", productName: "Banana Chips", category: "Snacks", price: 50, stock: 22, unit: "200 g", description: "Crispy banana chips, a popular savoury Indian snack.", image: "https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=900&q=85" },
  { sku: "FC-SNK-NUTS-002", productName: "Masala Peanuts", category: "Snacks", price: 80, stock: 7, unit: "250 g", description: "Crunchy roasted peanuts tossed with a lively Indian masala.", image: "https://images.unsplash.com/photo-1536591375667-f41c6999a68f?auto=format&fit=crop&w=900&q=85" },
];

const sampleProducts = products.map(
  (product, index) => {
    const expiryDate = product.expiryDays ? expiryInDays(product.expiryDays) : null;
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return {
      ...product,
      _id: `demo-${product.sku}`,
      lowStockThreshold: product.lowStockThreshold ?? 5,
      expiryDate,
      isActive: true,
      isAvailable: product.stock > 0 && (!expiryDate || expiryDate >= today),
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
