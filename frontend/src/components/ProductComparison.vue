<script setup>
import { X } from "@lucide/vue";

defineProps({
  detail: { type: Object, required: true },
});

defineEmits(["close", "open-seller"]);
</script>

<template>
  <div class="overlay">
    <section class="modal">
      <button class="icon-button close" type="button" aria-label="Close comparison" @click="$emit('close')">
        <X :size="20" />
      </button>

      <div class="comparison-header">
        <img :src="detail.product.imageUrl" :alt="detail.product.name" />
        <div>
          <p class="eyebrow">Product comparison</p>
          <h2>{{ detail.product.name }}</h2>
          <p>{{ detail.product.description }}</p>
        </div>
      </div>

      <table>
        <thead>
          <tr>
            <th>Seller</th>
            <th>City</th>
            <th>Price</th>
            <th>Discount</th>
            <th>Trust</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="offer in detail.comparisonOffers" :key="offer.id">
            <td><button type="button" @click="$emit('open-seller', offer.seller.id)">{{ offer.seller.name }}</button></td>
            <td>{{ offer.city }}</td>
            <td>¥{{ offer.offerPrice }}</td>
            <td>{{ offer.discountPercent }}%</td>
            <td>{{ offer.seller.trustScore }}</td>
            <td>{{ offer.seller.status }}</td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>
</template>
