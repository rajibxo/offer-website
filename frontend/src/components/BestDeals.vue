<script setup>
import { Award, CalendarDays, MapPin } from "@lucide/vue";

defineProps({
  bestDeals: { type: Array, required: true },
  eventDeals: { type: Array, required: true },
});

defineEmits(["open-product", "open-seller"]);
</script>

<template>
  <section class="section split">
    <div>
      <div class="section-heading">
        <p class="eyebrow"><Award :size="14" /> Best offers</p>
        <h2>Lowest price, nearest first</h2>
      </div>

      <article v-for="offer in bestDeals" :key="offer.id" class="deal-row">
        <img :src="offer.imageUrl" :alt="offer.productName" />
        <div>
          <h3>{{ offer.productName }}</h3>
          <p>{{ offer.brand }} · {{ offer.discountPercent }}% off · {{ offer.city }}</p>
          <strong>¥{{ offer.offerPrice }}</strong>
          <small v-if="offer.distanceKm"><MapPin :size="13" /> {{ offer.distanceKm }} km away</small>
        </div>
        <button type="button" @click="$emit('open-product', offer.productId)">Compare</button>
      </article>
    </div>

    <div>
      <div class="section-heading">
        <p class="eyebrow"><CalendarDays :size="14" /> Holiday deals</p>
        <h2>Occasion-based sections</h2>
      </div>

      <article v-for="offer in eventDeals" :key="offer.id" class="event-card">
        <img :src="offer.imageUrl" :alt="offer.productName" />
        <div class="event-card-body">
          <span>{{ offer.eventName }}</span>
          <h3>{{ offer.productName }}</h3>
          <p>{{ offer.seller.name }} · ¥{{ offer.offerPrice }}</p>
        </div>
        <button type="button" @click="$emit('open-seller', offer.seller.id)">Seller details</button>
      </article>
    </div>
  </section>
</template>
