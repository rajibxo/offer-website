<script setup>
import { reactive, watch } from "vue";
import { api } from "../services/api";
import { BadgeCheck, FileUp, Lock, Plus, Save, Trash2, X } from "@lucide/vue";

const props = defineProps({
  dashboard: { type: Object, required: true },
  canManage: { type: Boolean, default: false },
  sellerToken: { type: String, default: "" },
});

const emit = defineEmits(["close", "status-updated", "offer-updated"]);
const editableOffers = reactive({});
const savingOffers = reactive({});
const newProduct = reactive({
  productName: "",
  brand: "",
  category: "",
  subcategory: "",
  description: "",
  imageUrl: "",
  originalPrice: "",
  offerPrice: "",
  discountPercent: "",
  city: "",
  eventName: "",
  active: true,
});
const creatingProduct = reactive({ value: false });
const csvUpload = reactive({ file: null, message: "", errors: [] });

function syncOffers() {
  props.dashboard.offers.forEach((offer) => {
    editableOffers[offer.id] = {
      productName: offer.productName,
      brand: offer.brand,
      description: offer.description,
      imageUrl: offer.imageUrl,
      originalPrice: offer.originalPrice,
      offerPrice: offer.offerPrice,
      discountPercent: offer.discountPercent,
      city: offer.city,
      eventName: offer.eventName,
      active: offer.active,
    };
  });
}

async function changeStatus(status) {
  await api.updateSellerStatus(props.dashboard.seller.id, status);
  emit("status-updated", props.dashboard.seller.id);
}

async function saveOffer(offerId) {
  savingOffers[offerId] = true;

  try {
    await api.updateSellerOffer(props.dashboard.seller.id, offerId, editableOffers[offerId], props.sellerToken);
    emit("offer-updated", props.dashboard.seller.id);
  } finally {
    savingOffers[offerId] = false;
  }
}

async function createProduct() {
  creatingProduct.value = true;

  try {
    await api.createSellerOffer(props.dashboard.seller.id, newProduct, props.sellerToken);
    Object.assign(newProduct, {
      productName: "",
      brand: "",
      category: "",
      subcategory: "",
      description: "",
      imageUrl: "",
      originalPrice: "",
      offerPrice: "",
      discountPercent: "",
      city: "",
      eventName: "",
      active: true,
    });
    emit("offer-updated", props.dashboard.seller.id);
  } finally {
    creatingProduct.value = false;
  }
}

async function deleteOffer(offerId) {
  await api.deleteSellerOffer(props.dashboard.seller.id, offerId, props.sellerToken);
  emit("offer-updated", props.dashboard.seller.id);
}

async function setPublished(offerId, active) {
  editableOffers[offerId].active = active;
  await saveOffer(offerId);
}

async function uploadCsv() {
  if (!csvUpload.file) {
    csvUpload.message = "Choose a CSV file first.";
    return;
  }

  const result = await api.uploadSellerCsv(props.dashboard.seller.id, csvUpload.file, props.sellerToken);
  csvUpload.message = `${result.created} listing${result.created === 1 ? "" : "s"} uploaded.`;
  csvUpload.errors = result.errors;
  csvUpload.file = null;
  emit("offer-updated", props.dashboard.seller.id);
}

function handleCsvFile(event) {
  csvUpload.file = event.target.files?.[0] || null;
  csvUpload.message = "";
  csvUpload.errors = [];
}

watch(() => props.dashboard, syncOffers, { immediate: true });
</script>

<template>
  <div class="overlay">
    <section class="modal dashboard">
      <button class="icon-button close" type="button" aria-label="Close seller dashboard" @click="$emit('close')">
        <X :size="20" />
      </button>

      <header class="dashboard-header">
        <div>
          <p class="eyebrow">Seller dashboard</p>
          <h2>{{ dashboard.seller.name }}</h2>
          <p>{{ dashboard.seller.city }} · Status: {{ dashboard.seller.status }}</p>
        </div>
        <strong class="trust-score">{{ dashboard.seller.trustScore }}</strong>
      </header>

      <div class="metric-grid">
        <article><span>Products</span><strong>{{ dashboard.metrics.totalProducts }}</strong></article>
        <article><span>Offers</span><strong>{{ dashboard.metrics.totalOffers }}</strong></article>
        <article><span>Sales</span><strong>{{ dashboard.metrics.totalSales }}</strong></article>
        <article><span>Views</span><strong>{{ dashboard.metrics.totalViews }}</strong></article>
      </div>

      <p v-if="dashboard.seller.verifiedBadge" class="badge-line"><BadgeCheck :size="18" /> Trusted seller badge visible to users</p>
      <p class="review-notes">{{ dashboard.seller.reviewNotes }}</p>

      <h3>Visible user ratings and flags</h3>
      <article v-for="review in dashboard.seller.reviews" :key="review.userName + review.comment" class="review-row">
        <strong>{{ review.userName }} · {{ review.rating }}/5</strong>
        <p>{{ review.comment }}</p>
        <span v-if="review.misleadingPriceFlag">Flagged misleading price/discount</span>
      </article>

      <div v-if="!canManage" class="locked-panel">
        <Lock :size="18" />
        <p>Store controls are available only after logging in from Seller account.</p>
      </div>

      <template v-if="canManage">
        <h3>Manage products</h3>

        <section class="manager-panel">
          <div>
            <p class="eyebrow">Add product</p>
            <h4>Add a new product listing</h4>
          </div>

          <form class="store-control-form" @submit.prevent="createProduct">
            <label>
              <span>Product name</span>
              <input v-model="newProduct.productName" type="text" required />
            </label>
            <label>
              <span>Brand</span>
              <input v-model="newProduct.brand" type="text" required />
            </label>
            <label>
              <span>Category</span>
              <input v-model="newProduct.category" type="text" placeholder="Electronics" required />
            </label>
            <label>
              <span>Subcategory</span>
              <input v-model="newProduct.subcategory" type="text" placeholder="Phones" required />
            </label>
            <label>
              <span>Original price</span>
              <input v-model="newProduct.originalPrice" type="number" min="0" step="0.01" required />
            </label>
            <label>
              <span>Offer price</span>
              <input v-model="newProduct.offerPrice" type="number" min="0" step="0.01" required />
            </label>
            <label>
              <span>Discount %</span>
              <input v-model="newProduct.discountPercent" type="number" min="0" max="100" required />
            </label>
            <label>
              <span>City</span>
              <input v-model="newProduct.city" type="text" :placeholder="dashboard.seller.city" />
            </label>
            <label>
              <span>Event / holiday</span>
              <input v-model="newProduct.eventName" type="text" placeholder="Ramadan, Eid, 七夕..." />
            </label>
            <label class="wide-field">
              <span>Description</span>
              <textarea v-model="newProduct.description" rows="3" required></textarea>
            </label>
            <label class="wide-field">
              <span>Image URL</span>
              <input v-model="newProduct.imageUrl" type="url" />
            </label>
            <label class="switch-row">
              <input v-model="newProduct.active" type="checkbox" />
              <span>Publish immediately</span>
            </label>
            <button class="primary-button" type="submit" :disabled="creatingProduct.value">
              <Plus :size="16" />
              {{ creatingProduct.value ? "Adding..." : "Add product" }}
            </button>
          </form>
        </section>

        <section class="manager-panel">
          <div>
            <p class="eyebrow">CSV upload</p>
            <h4>Upload full product listings</h4>
            <p class="review-notes">Columns: product_name, brand, category, subcategory, description, image_url, original_price, offer_price, discount_percent, city, event_name, active.</p>
          </div>
          <div class="csv-upload-row">
            <input type="file" accept=".csv,text/csv" @change="handleCsvFile" />
            <button class="secondary-button" type="button" @click="uploadCsv">
              <FileUp :size="16" />
              Upload CSV
            </button>
          </div>
          <p v-if="csvUpload.message" class="success-line">{{ csvUpload.message }}</p>
          <ul v-if="csvUpload.errors.length" class="csv-error-list">
            <li v-for="error in csvUpload.errors" :key="error">{{ error }}</li>
          </ul>
        </section>

        <h3>Existing products</h3>
      </template>

      <div v-if="canManage" class="store-control-list">
        <article v-for="offer in dashboard.offers" :key="offer.id" class="store-control-card">
          <div class="store-control-media">
            <img :src="editableOffers[offer.id]?.imageUrl" :alt="editableOffers[offer.id]?.productName" />
            <label class="switch-row">
              <input v-model="editableOffers[offer.id].active" type="checkbox" />
              <span>{{ editableOffers[offer.id].active ? "Published" : "Unpublished" }}</span>
            </label>
          </div>

          <div class="store-control-form">
            <label>
              <span>Product name</span>
              <input v-model="editableOffers[offer.id].productName" type="text" />
            </label>
            <label>
              <span>Brand</span>
              <input v-model="editableOffers[offer.id].brand" type="text" />
            </label>
            <label class="wide-field">
              <span>Description</span>
              <textarea v-model="editableOffers[offer.id].description" rows="3"></textarea>
            </label>
            <label class="wide-field">
              <span>Image URL</span>
              <input v-model="editableOffers[offer.id].imageUrl" type="url" />
            </label>
            <label>
              <span>Original price</span>
              <input v-model="editableOffers[offer.id].originalPrice" type="number" min="0" step="0.01" />
            </label>
            <label>
              <span>Offer price</span>
              <input v-model="editableOffers[offer.id].offerPrice" type="number" min="0" step="0.01" />
            </label>
            <label>
              <span>Discount %</span>
              <input v-model="editableOffers[offer.id].discountPercent" type="number" min="0" max="100" />
            </label>
            <label>
              <span>City</span>
              <input v-model="editableOffers[offer.id].city" type="text" />
            </label>
            <label>
              <span>Event / holiday</span>
              <input v-model="editableOffers[offer.id].eventName" type="text" placeholder="Ramadan, Eid, 七夕..." />
            </label>

            <div class="store-control-stats">
              <span>{{ offer.salesCount }} sales</span>
              <span>{{ offer.viewsCount }} views</span>
            </div>

            <button class="primary-button" type="button" :disabled="savingOffers[offer.id]" @click="saveOffer(offer.id)">
              <Save :size="16" />
              {{ savingOffers[offer.id] ? "Saving..." : "Save product and offer" }}
            </button>
            <button class="secondary-button" type="button" @click="setPublished(offer.id, !editableOffers[offer.id].active)">
              {{ editableOffers[offer.id].active ? "Unpublish product" : "Publish product" }}
            </button>
            <button class="danger-button" type="button" @click="deleteOffer(offer.id)">
              <Trash2 :size="16" />
              Delete product
            </button>
          </div>
        </article>
      </div>
    </section>
  </div>
</template>
