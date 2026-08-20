<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { ChevronDown, ExternalLink, Store, UserRound } from "@lucide/vue";

const props = defineProps({
  siteConfiguration: { type: Object, required: true },
  categories: { type: Array, required: true },
  banners: { type: Array, required: true },
  selectedCategory: { type: String, default: "" },
});

const emit = defineEmits(["select-category", "seller-account", "user-account"]);
const openCategory = ref("");
const activeBannerIndex = ref(0);
let timerId = null;

const activeBanner = computed(() => props.banners[activeBannerIndex.value] || null);

function select(category, subcategory = "") {
  openCategory.value = "";
  emit("select-category", { category, subcategory });
}

function showBanner(index) {
  activeBannerIndex.value = index;
}

onMounted(() => {
  timerId = window.setInterval(() => {
    if (props.banners.length > 1) {
      activeBannerIndex.value = (activeBannerIndex.value + 1) % props.banners.length;
    }
  }, 5000);
});

onBeforeUnmount(() => {
  window.clearInterval(timerId);
});
</script>

<template>
  <section class="storefront-top">
    <aside class="storefront-sidebar">
      <a class="brand-mark" href="/" aria-label="Offer Platform home">
        <span class="logo-box">
          <img v-if="siteConfiguration.logoUrl" :src="siteConfiguration.logoUrl" :alt="siteConfiguration.siteName" />
          <Store v-else :size="28" />
        </span>
        <span>
          <strong>{{ siteConfiguration.siteName }}</strong>
          <small>{{ siteConfiguration.tagline }}</small>
        </span>
      </a>

      <nav class="main-category-nav" aria-label="Main categories">
        <p class="eyebrow">Main categories</p>
        <article v-for="category in categories" :key="category.id" class="nav-category-card" :class="{ active: selectedCategory === category.name }">
          <div class="nav-category-row">
            <button class="nav-category-select" type="button" @click="select(category.name)">{{ category.name }}</button>
            <button class="nav-category-toggle" type="button" :aria-label="`Show ${category.name} subcategories`" :title="`Show ${category.name} subcategories`" @click="openCategory = openCategory === category.name ? '' : category.name">
              <ChevronDown :size="17" />
            </button>
          </div>

          <div v-if="openCategory === category.name" class="nav-subcategories">
            <button type="button" @click="select(category.name)">All {{ category.name }}</button>
            <button v-for="sub in category.subcategories" :key="sub.id" type="button" @click="select(category.name, sub.name)">
              {{ sub.name }}
            </button>
          </div>
        </article>
      </nav>
    </aside>

    <div v-if="activeBanner" class="banner-slider">
      <div class="account-actions">
        <button type="button" @click="emit('seller-account')"><Store :size="16" /> Seller account</button>
        <button type="button" @click="emit('user-account')"><UserRound :size="16" /> User account</button>
      </div>

      <a class="banner-slide" :href="activeBanner.destinationUrl || '#'" target="_blank" rel="noreferrer" :style="{ backgroundImage: `linear-gradient(90deg, rgba(15,23,42,.78), rgba(15,23,42,.20)), url(${activeBanner.imageUrl})` }">
        <span class="banner-label">Admin controlled banner</span>
        <h1>{{ activeBanner.title }}</h1>
        <p>{{ activeBanner.subtitle }}</p>
        <strong>Open offer <ExternalLink :size="18" /></strong>
      </a>

      <div class="banner-dots" aria-label="Banner selector">
        <button v-for="(banner, index) in banners" :key="banner.id" type="button" :class="{ active: index === activeBannerIndex }" :aria-label="`Show ${banner.title}`" @click="showBanner(index)"></button>
      </div>
    </div>
  </section>
</template>
