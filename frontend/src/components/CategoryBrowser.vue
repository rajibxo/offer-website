<script setup>
import { ref } from "vue";
import { ChevronDown } from "@lucide/vue";

defineProps({
  categories: { type: Array, required: true },
});

const emit = defineEmits(["select-category"]);
const openCategory = ref("");

function select(category, subcategory = "") {
  emit("select-category", { category, subcategory });
}
</script>

<template>
  <section class="section">
    <div class="section-heading">
      <p class="eyebrow">Categories</p>
      <h2>Browse by category and subcategory</h2>
    </div>

    <div class="category-grid">
      <article v-for="category in categories" :key="category.id" class="category-card">
        <button class="category-button" type="button" @click="openCategory = openCategory === category.name ? '' : category.name">
          <span>{{ category.name }}</span>
          <ChevronDown :size="18" />
        </button>

        <div v-if="openCategory === category.name" class="subcategory-list">
          <button type="button" @click="select(category.name)">All {{ category.name }}</button>
          <button v-for="sub in category.subcategories" :key="sub.id" type="button" @click="select(category.name, sub.name)">
            {{ sub.name }}
          </button>
        </div>
      </article>
    </div>
  </section>
</template>
