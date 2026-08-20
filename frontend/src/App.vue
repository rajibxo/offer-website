<script setup>
import { computed, nextTick, onMounted, reactive, ref } from "vue";
import AccountAccessModal from "./components/AccountAccessModal.vue";
import BestDeals from "./components/BestDeals.vue";
import HeroSearch from "./components/HeroSearch.vue";
import OfferGrid from "./components/OfferGrid.vue";
import ProductComparison from "./components/ProductComparison.vue";
import SellerDashboard from "./components/SellerDashboard.vue";
import StorefrontTop from "./components/StorefrontTop.vue";
import { api } from "./services/api";
import { getBrowserLocation, reverseGeocodeWithGoogle } from "./services/location";

const loading = ref(true);
const error = ref("");
const home = ref({ siteConfiguration: { siteName: "OfferKi", tagline: "Local deals marketplace", logoUrl: "" }, advertisements: [], categories: [], bestDeals: [], eventDeals: [], offers: [] });
const selectedProduct = ref(null);
const selectedSeller = ref(null);
const selectedSellerCanManage = ref(false);
const accountModalMode = ref("");
const sellerSession = ref({ token: "", sellerId: null });
const locationName = ref("Finding your location...");
const locationStatus = ref("loading");

const filters = reactive({
  search: "",
  category: "",
  subcategory: "",
  brand: "",
  city: "",
  event: "",
  minDiscount: "",
  maxPrice: "",
  lat: "32.0603",
  lng: "118.7969",
});

const cities = computed(() => [...new Set(home.value.offers.map((offer) => offer.city))]);
const brands = computed(() => [...new Set(home.value.offers.map((offer) => offer.brand))]);
const events = computed(() => [...new Set(home.value.offers.map((offer) => offer.eventName).filter(Boolean))]);

async function loadHome() {
  loading.value = true;
  error.value = "";

  try {
    home.value = await api.getHome(filters);
  } catch (requestError) {
    error.value = requestError.message;
  } finally {
    loading.value = false;
  }
}

function nearestMarketplaceCity() {
  const nearbyOffer = home.value.offers
    .filter((offer) => Number.isFinite(offer.distanceKm))
    .sort((left, right) => left.distanceKm - right.distanceKm)[0];

  return nearbyOffer?.city ? `Near ${nearbyOffer.city}` : "Location unavailable";
}

async function detectLocation() {
  locationStatus.value = "loading";
  locationName.value = "Finding your location...";

  try {
    const position = await getBrowserLocation();
    filters.lat = position.latitude.toFixed(4);
    filters.lng = position.longitude.toFixed(4);
    await loadHome();

    try {
      locationName.value = await reverseGeocodeWithGoogle(position.latitude, position.longitude);
      locationStatus.value = "google";
    } catch {
      locationName.value = nearestMarketplaceCity();
      locationStatus.value = "fallback";
    }
  } catch {
    locationName.value = nearestMarketplaceCity();
    locationStatus.value = "fallback";
  }
}

async function openProduct(productId) {
  selectedProduct.value = await api.getProduct(productId);
}

async function openSeller(sellerId) {
  selectedSeller.value = await api.getSellerDashboard(sellerId);
  selectedSellerCanManage.value = sellerSession.value.sellerId === sellerId;
}

async function refreshSeller(sellerId) {
  await openSeller(sellerId);
  await loadHome();
}

function openAccountModal(mode) {
  accountModalMode.value = mode;
}

function handleSellerLogin(session) {
  sellerSession.value = { token: session.token, sellerId: session.dashboard.seller.id };
  selectedSeller.value = session.dashboard;
  selectedSellerCanManage.value = true;
  accountModalMode.value = "";
}

async function applyCategory(selection) {
  filters.category = selection.category;
  filters.subcategory = selection.subcategory;
  await loadHome();
  await nextTick();
  document.getElementById("category-results")?.scrollIntoView({ behavior: "auto", block: "start" });
}

onMounted(async () => {
  await loadHome();
  await detectLocation();
});
</script>

<template>
  <main>
    <StorefrontTop :site-configuration="home.siteConfiguration" :categories="home.categories" :banners="home.advertisements" :selected-category="filters.category" @select-category="applyCategory" @seller-account="openAccountModal('seller')" @user-account="openAccountModal('user')" />
    <HeroSearch :filters="filters" :cities="cities" :brands="brands" :events="events" :location-name="locationName" :location-status="locationStatus" @search="loadHome" @detect-location="detectLocation" />

    <p v-if="error" class="notice error">{{ error }}</p>
    <p v-else-if="loading" class="notice">Loading offers...</p>

    <template v-else>
      <BestDeals :best-deals="home.bestDeals" :event-deals="home.eventDeals" @open-product="openProduct" @open-seller="openSeller" />
      <OfferGrid :offers="home.offers" :category="filters.category" :subcategory="filters.subcategory" @open-product="openProduct" @open-seller="openSeller" />
      <ProductComparison v-if="selectedProduct" :detail="selectedProduct" @close="selectedProduct = null" @open-seller="openSeller" />
      <SellerDashboard v-if="selectedSeller" :dashboard="selectedSeller" :can-manage="selectedSellerCanManage" :seller-token="sellerSession.token" @close="selectedSeller = null" @status-updated="refreshSeller" @offer-updated="refreshSeller" />
      <AccountAccessModal v-if="accountModalMode" :mode="accountModalMode" @close="accountModalMode = ''" @seller-login="handleSellerLogin" />
    </template>
  </main>
</template>
