let username = localStorage.getItem("username");
let sessionId = "";
let firstMessageSent = true;

document.addEventListener("DOMContentLoaded", async () => {
  console.log("✅ [DOM LOADED]");
  if (!username) {
    console.warn("⚠️ [GİRİŞ HATASI] Username bulunamadı, yönlendiriliyor.");
    window.location.href = "/";
    return;
  }

  document.getElementById("greet-user").innerText = username;
  console.log("👤 [USERNAME]", username);

  try {
    const res = await fetch(`/sessions/${username}`, {cache: "no-store"});
    const data = await res.json();
    console.log("📦 [SESSION LIST FETCHED]", data.sessions);

    sessionId = data.sessions[0] || createNewSessionId();
    console.log("🎯 [SEÇİLEN SESSION ID]", sessionId);

    loadSessionList(data.sessions);
    loadMessages(sessionId);
  } catch (err) {
    console.error("❌ [SESSION FETCH ERROR]", err);
  }
});

function loadSessionList(sessions) {
  console.log("🔄 [LOAD SESSION LIST] Liste yenileniyor:", sessions);
  const list = document.getElementById("session-list");
  list.innerHTML = "";

  sessions.forEach(id => {
    console.log("➕ [SESSION ENTRY]", id);
    const li = document.createElement("li");
    li.innerText = id;
    li.style.cursor = "pointer";

    if (id === sessionId) {
      li.classList.add("active-session");
      console.log("🎯 [AKTİF SESSION]", id);
    }

    li.onclick = () => {
      console.log("🖱️ [SESSION TIKLANDI]", id);
      sessionId = id;
      firstMessageSent = true;
      loadMessages(sessionId);
      loadSessionList(sessions); // yeniden yükle ve vurgula
    };

    list.appendChild(li); // yeni session’lar üste
  });
}

function createNewSessionId() {
  const newId = crypto.randomUUID().slice(0, 8);
  console.log("🆕 [YENİ SESSION ID OLUŞTU]", newId);
  return newId;
}

async function startNewSession() {
  sessionId = createNewSessionId();
  firstMessageSent = false;
  console.log("🚀 [YENİ SESSION BAŞLATILDI]", sessionId);
  await loadMessages(sessionId);
}

async function loadMessages(sessionId) {
  console.log("📩 [MESAJLAR YÜKLENİYOR] Session ID:", sessionId);
  try {
    const res = await fetch(`/sessions/${username}/${sessionId}`, {cache: "no-store"});
    const data = await res.json();
    console.log("📥 [GELEN MESAJLAR]", data.messages);

    const container = document.getElementById("chat-messages");
    container.innerHTML = "";

    data.messages.forEach((msg, index) => {
      const div = document.createElement("div");
      div.classList.add("message");

      if (msg.type === "human") {
        div.classList.add("user-message");
      } else {
        div.classList.add("ai-message");
      }

      div.innerHTML = marked.parse(msg.content || "");
      container.appendChild(div);

      console.log(`💬 [${index}] ${msg.type.toUpperCase()} MESAJ:`, msg.content);
    });

    scrollToBottom();
  } catch (err) {
    console.error("❌ [MESAJ YÜKLEME HATASI]", err);
  }
}

function scrollToBottom() {
  const el = document.getElementById("chat-messages");
  el.scrollTop = el.scrollHeight;
  console.log("⬇️ [SCROLL AŞAĞIYA ALINDI]");
}

function renderProductCard(product) {
  console.log("📦 [ÜRÜN KARTI OLUŞTURULUYOR]", product);
  const card = document.createElement("div");
  card.className = "product-card";

  const name = document.createElement("h4");
  name.innerText = product.product_name;

  const firm = document.createElement("p");
  firm.innerText = `Firma: ${product.company_info?.company_name || "-"}`;

  const brand = document.createElement("p");
  brand.innerText = `Marka: ${product.brand}`;

  const stock = document.createElement("p");
  stock.innerText = `Stok: ${product.stock_quantity}`;

  const price = document.createElement("p");
  price.innerText = `Fiyat: ${product.retail_price} TL`;

  const buttonGroup = document.createElement("div");
  buttonGroup.style.display = "flex";
  buttonGroup.style.gap = "8px";
  buttonGroup.style.marginTop = "10px";

  const detailBtn = document.createElement("button");
  detailBtn.innerText = "🔍 Detay";
  detailBtn.className = "detail-button";
  detailBtn.onclick = () => showProductPopup(product);

  const orderBtn = document.createElement("button");
  orderBtn.innerText = "🛒 Sipariş Ver";
  orderBtn.className = "order-button";
  orderBtn.onclick = () => alert(`Sipariş verildi: ${product.product_name}`);

  buttonGroup.appendChild(detailBtn);
  buttonGroup.appendChild(orderBtn);

  card.appendChild(name);
  card.appendChild(firm);
  card.appendChild(brand);
  card.appendChild(stock);
  card.appendChild(price);
  card.appendChild(buttonGroup); // 👈 butonları birlikte ekliyoruz

  return card;
}


function showProductPopup(product) {
  console.log("🪟 [POPUP AÇILIYOR] Ürün Detay:", product);

  const overlay = document.createElement("div");
  overlay.className = "modal-overlay";

  const modal = document.createElement("div");
  modal.className = "modal-content";

  const title = document.createElement("h3");
  title.innerText = product.product_name;

  const firm = document.createElement("p");
  firm.innerHTML = `<strong>Firma:</strong> ${product.company_info?.company_name || "-"}`;
  const contact = document.createElement("p");
  contact.innerHTML = `<strong>Yetkili:</strong> ${product.company_info?.contact_name || "-"}<br>
                       <strong>Ünvan:</strong> ${product.company_info?.title || "-"}<br>
                       <strong>Telefon:</strong> ${product.company_info?.phone || "-"}<br>
                       <strong>Email:</strong> ${product.company_info?.email || "-"}`;

  const desc = document.createElement("p");
  desc.innerHTML = `<strong>Açıklama:</strong><br>${product.description}`;

  const specWrapper = document.createElement("div");
  specWrapper.style.marginTop = "10px";

  try {
    const specData = JSON.parse(product.product_specifications.replace(/"=>/g, '":').replace(/"key":/g, '"label":'));
    const specs = specData.product_specification || [];

    specs.forEach(spec => {
      const item = document.createElement("p");
      item.innerHTML = `<strong>${spec.label}:</strong> ${spec.value}`;
      specWrapper.appendChild(item);
    });
  } catch (err) {
    console.warn("⚠️ [SPEC PARSE ERROR]", err);
  }

  const closeBtn = document.createElement("button");
  closeBtn.innerText = "Kapat";
  closeBtn.className = "close-button";
  closeBtn.onclick = () => document.body.removeChild(overlay);

  modal.appendChild(title);
  modal.appendChild(firm);
  modal.appendChild(contact);
  modal.appendChild(desc);
  modal.appendChild(specWrapper);
  modal.appendChild(closeBtn);
  overlay.appendChild(modal);
  document.body.appendChild(overlay);
}

async function sendMessage() {
  const input = document.getElementById("message");
  const message = input.value.trim();
  if (!message) return;

  const container = document.getElementById("chat-messages");
  const companyId = localStorage.getItem("company_id");

  console.log("📤 [MESAJ GÖNDERİLİYOR]");
  console.log("   ➤ Username:", username);
  console.log("   ➤ Session ID:", sessionId);
  console.log("   ➤ Company ID:", companyId);
  console.log("   ➤ Mesaj:", message);

  const userMsg = document.createElement("div");
  userMsg.classList.add("message", "user-message");
  userMsg.innerText = message;
  container.appendChild(userMsg);
  scrollToBottom();

  const typingIndicator = document.createElement("div");
  typingIndicator.classList.add("message", "ai-message");
  typingIndicator.id = "typing-indicator";
  typingIndicator.innerText = "yazıyor...";
  container.appendChild(typingIndicator);
  scrollToBottom();

  input.value = "";

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        input: message,
        username,
        session_id: sessionId,
        company_id: companyId
      }),
    });

    const data = await res.json();
    document.getElementById("typing-indicator").remove();

    console.log("✅ [YANIT GELDİ]");
    console.log("   ➤ response:", data.response);
    console.log("   ➤ tool_data:", data.tool_data);

    const botMsg = document.createElement("div");
    botMsg.classList.add("message", "ai-message");
    botMsg.innerHTML = marked.parse(data.response || "");
    container.appendChild(botMsg);
    scrollToBottom();

    if (Array.isArray(data.tool_data)) {
      const productGrid = document.createElement("div");
      productGrid.className = "product-grid";

      data.tool_data.forEach((product, index) => {
        console.log(`📦 [ÜRÜN ${index + 1}]`, product);
        const card = renderProductCard(product);
        productGrid.appendChild(card);
      });

      container.appendChild(productGrid);
      scrollToBottom();
    }

    // 🔄 Yeni bir session eklenmiş mi diye kontrol et
    if (!firstMessageSent) {
      firstMessageSent = true;

      let attempts = 0;
      let updatedSessions = [];
      console.log("🕵️ [YENİ SESSION LİSTESİ KONTROL EDİLİYOR]");

      while (attempts < 5) {
        console.log(`🔁 Deneme ${attempts + 1}`);
        const sessionRes = await fetch(`/sessions/${username}`, {cache: "no-store"});
        const sessionData = await sessionRes.json();
        const sessions = sessionData.sessions;

        console.log("   ➤ Güncel sessions:", sessions);
        console.log("   ➤ Aranan sessionId:", sessionId);

        if (sessions.includes(sessionId)) {
          console.log("✅ Yeni session listeye eklenmiş.");
          updatedSessions = sessions;
          break;
        } else {
          console.log("❌ Henüz eklenmemiş, tekrar denenecek...");
        }

        attempts++;
        await new Promise(resolve => setTimeout(resolve, 300));
      }

      if (updatedSessions.length > 0) {
        console.log("🔄 [LISTE GÜNCELLENİYOR]");
        loadSessionList(updatedSessions);
      } else {
        console.warn("⚠️ 5 denemede de session listede görünmedi.");
      }
    }

  } catch (err) {
    document.getElementById("typing-indicator").innerText = "⚠️ Yanıt alınamadı.";
    console.error("❌ [SEND MESSAGE ERROR]", err);
  }
}
