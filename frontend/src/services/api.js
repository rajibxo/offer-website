const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

function toQueryString(params) {
  const cleanParams = Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined);
  return new URLSearchParams(cleanParams).toString();
}

async function fetchJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);

  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`);
  }

  return response.json();
}

export const api = {
  getHome(filters) {
    const query = toQueryString(filters);
    return fetchJson(`/home/${query ? `?${query}` : ""}`);
  },
  getOffers(filters) {
    const query = toQueryString(filters);
    return fetchJson(`/offers/${query ? `?${query}` : ""}`);
  },
  getProduct(productId) {
    return fetchJson(`/products/${productId}/`);
  },
  getSellerDashboard(sellerId) {
    return fetchJson(`/sellers/${sellerId}/dashboard/`);
  },
  sellerLogin(credentials) {
    return fetchJson("/sellers/login/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(credentials),
    });
  },
  sellerRegister(payload) {
    return fetchJson("/sellers/register/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },
  updateSellerStatus(sellerId, status) {
    return fetchJson(`/sellers/${sellerId}/status/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
  },
  updateSellerOffer(sellerId, offerId, payload, sellerToken) {
    return fetchJson(`/sellers/${sellerId}/offers/${offerId}/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Seller-Token": sellerToken },
      body: JSON.stringify(payload),
    });
  },
  createSellerOffer(sellerId, payload, sellerToken) {
    return fetchJson(`/sellers/${sellerId}/offers/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Seller-Token": sellerToken },
      body: JSON.stringify(payload),
    });
  },
  deleteSellerOffer(sellerId, offerId, sellerToken) {
    return fetchJson(`/sellers/${sellerId}/offers/${offerId}/delete/`, {
      method: "POST",
      headers: { "X-Seller-Token": sellerToken },
    });
  },
  uploadSellerCsv(sellerId, file, sellerToken) {
    const formData = new FormData();
    formData.append("file", file);
    return fetchJson(`/sellers/${sellerId}/offers/upload-csv/`, {
      method: "POST",
      headers: { "X-Seller-Token": sellerToken },
      body: formData,
    });
  },
};
