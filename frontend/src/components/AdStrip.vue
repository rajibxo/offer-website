<script setup>
defineProps({
  ads: { type: Array, required: true },
});
</script>

<template>
  <section class="section">
    <div class="section-heading">
      <p class="eyebrow">Advertisements</p>
      <h2>Platform promotions</h2>
    </div>

    <div class="ad-grid">
      <article v-for="ad in ads" :key="ad.id" class="ad-card" :style="{ backgroundImage: `linear-gradient(90deg, rgba(17,24,39,.84), rgba(17,24,39,.35)), url(${ad.imageUrl})` }">
        <h3>{{ ad.title }}</h3>
        <p>{{ ad.subtitle }}</p>
      </article>
    </div>
  </section>
</template>
