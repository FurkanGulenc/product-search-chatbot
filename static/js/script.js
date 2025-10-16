let username = "";

async function login() {
  username = document.getElementById("username").value;

  const res = await fetch("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username }),
  });

  if (!res.ok) {
    alert("Kullanıcı bulunamadı");
    return;
  }

  const data = await res.json();

  // ❗️ Kullanıcı bilgilerini localStorage'a kaydet
  localStorage.setItem("username", data.username);
  localStorage.setItem("company_id", data.company_id);  // ✅ company_id kaydı
  localStorage.setItem("company_name", data.company_name);  // (opsiyonel)

  // ❗️ Chat sayfasına yönlendir
  window.location.href = "/static/html/chat.html";
}
