<script setup>
import { LocateFixed, MapPin, Search, SlidersHorizontal } from "@lucide/vue";

defineProps({
  filters: { type: Object, required: true },
  cities: { type: Array, required: true },
  brands: { type: Array, required: true },
  events: { type: Array, required: true },
  locationName: { type: String, required: true },
  locationStatus: { type: String, required: true },
});

defineEmits(["search", "detect-location"]);
</script>

<template>
  <section class="hero">
    <div class="hero-heading">
      <div>
        <p class="eyebrow">Location-aware marketplace</p>
        <h1>Find your best offer</h1>
        <p class="hero-copy">Search, compare sellers, and bring nearby deals to the top.</p>
      </div>
      <div class="location-summary" :class="`location-${locationStatus}`">
        <span class="location-icon"><MapPin :size="19" /></span>
        <span>
          <small>Your location</small>
          <strong>{{ locationName }}</strong>
        </span>
        <button class="icon-button" type="button" aria-label="Detect current location" title="Detect current location" :disabled="locationStatus === 'loading'" @click="$emit('detect-location')">
          <LocateFixed :size="18" />
        </button>
      </div>
    </div>

    <form class="search-panel" @submit.prevent="$emit('search')">
      <label class="search-box">
        <Search :size="20" />
        <input v-model="filters.search" type="search" placeholder="Search product, brand, or seller" />
      </label>

      <div class="filter-grid">
        <label>
          <span>Brand</span>
          <select v-model="filters.brand">
            <option value="">All brands</option>
            <option v-for="brand in brands" :key="brand" :value="brand">{{ brand }}</option>
          </select>
        </label>

        <label>
          <span>City</span>
          <select v-model="filters.city">
            <option value="">All cities</option>
            <option v-for="city in cities" :key="city" :value="city">{{ city }}</option>
          </select>
        </label>

        <label>
          <span>Event</span>
          <select v-model="filters.event">
            <option value="">All events</option>
            <option v-for="event in events" :key="event" :value="event">{{ event }}</option>
          </select>
        </label>

        <label>
          <span>Min discount</span>
          <input v-model="filters.minDiscount" type="number" min="0" max="90" placeholder="20" />
        </label>

        <label>
          <span>Max price</span>
          <input v-model="filters.maxPrice" type="number" min="0" placeholder="5000" />
        </label>

      </div>

      <button class="primary-button" type="submit">
        <SlidersHorizontal :size="18" />
        Apply filters
      </button>
    </form>
  </section>
</template>
