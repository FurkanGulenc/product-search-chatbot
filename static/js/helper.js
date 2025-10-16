// static/js/helper.js

export function renderProductCard(product) {
    const card = document.createElement("div");
    card.className = "product-card";
  
    const title = document.createElement("h4");
    title.innerText = product.product_name;
  
    const desc = document.createElement("p");
    desc.innerText = product.description.slice(0, 180) + "...";
  
    const price = document.createElement("strong");
    price.innerText = `Fiyat: ${product.retail_price} TL`;
  
    const brand = document.createElement("p");
    brand.innerText = `Marka: ${product.brand}`;
  
    const stock = document.createElement("p");
    stock.innerText = `Stok: ${product.stock_quantity}`;
  
    const company = document.createElement("p");
    company.innerText = `Firma: ${product.company_info?.company_name || "-"}`;
  
    card.appendChild(title);
    card.appendChild(desc);
    card.appendChild(price);
    card.appendChild(brand);
    card.appendChild(stock);
    card.appendChild(company);
  
    return card;
  }
  