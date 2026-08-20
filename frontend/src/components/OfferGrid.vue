<script setup>
import { BadgeCheck, Flag, Star } from "@lucide/vue";

defineProps({
  offers: { type: Array, required: true },
  category: { type: String, default: "" },
  subcategory: { type: String, default: "" },
});

defineEmits(["open-product", "open-seller"]);
</script>

<template>
  <section id="category-results" class="section results-section">
    <div class="section-heading">
      <p class="eyebrow">{{ category ? "Category results" : "Filtered results" }}</p>
      <h2>{{ subcategory || category || "All visible offers" }}</h2>
      <span class="result-count">{{ offers.length }} offer{{ offers.length === 1 ? "" : "s" }}</span>
    </div>

    <div class="offer-grid">
      <article v-for="offer in offers" :key="offer.id" class="offer-card">
        <img :src="offer.imageUrl" :alt="offer.productName" />
        <div class="offer-card-body">
          <div class="card-title-line">
            <h3>{{ offer.productName }}</h3>
            <span>{{ offer.discountPercent }}%</span>
          </div>
          <p>{{ offer.description }}</p>
          <dl>
            <div><dt>Brand</dt><dd>{{ offer.brand }}</dd></div>
            <div><dt>City</dt><dd>{{ offer.city }}</dd></div>
            <div><dt>Price</dt><dd>¥{{ offer.offerPrice }}</dd></div>
            <div><dt>Original</dt><dd>¥{{ offer.originalPrice }}</dd></div>
          </dl>
          <button class="seller-link" type="button" @click="$emit('open-seller', offer.seller.id)">
            <BadgeCheck v-if="offer.seller.verifiedBadge" :size="16" />
            <Star v-else :size="16" />
            {{ offer.seller.name }} · Trust {{ offer.seller.trustScore }}
          </button>
          <p v-if="offer.seller.status !== 'active'" class="flag"><Flag :size="14" /> {{ offer.seller.status }}</p>
          <button class="secondary-button" type="button" @click="$emit('open-product', offer.productId)">Compare suppliers</button>
        </div>
      </article>
    </div>
  </section>
</template>
