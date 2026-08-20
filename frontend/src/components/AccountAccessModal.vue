<script setup>
import { reactive, ref } from "vue";
import { LogIn, Store, X } from "@lucide/vue";
import { api } from "../services/api";

defineProps({
  mode: { type: String, required: true },
});

const emit = defineEmits(["close", "seller-login"]);
const form = reactive({ email: "nanjing@example.com", loginCode: "seller123" });
const registerForm = reactive({ name: "", email: "", city: "", loginCode: "" });
const error = ref("");
const registerError = ref("");
const loading = ref(false);
const registering = ref(false);
const sellerMode = ref("login");

async function loginSeller() {
  loading.value = true;
  error.value = "";

  try {
    const session = await api.sellerLogin(form);
    emit("seller-login", session);
  } catch (requestError) {
    error.value = "Seller login failed. Check email and login code.";
  } finally {
    loading.value = false;
  }
}

async function registerSeller() {
  registering.value = true;
  registerError.value = "";

  try {
    const session = await api.sellerRegister(registerForm);
    emit("seller-login", session);
  } catch (requestError) {
    registerError.value = "Could not register this seller account. Use a unique email and complete the required fields.";
  } finally {
    registering.value = false;
  }
}
</script>

<template>
  <div class="overlay">
    <section class="modal account-modal">
      <button class="icon-button close" type="button" aria-label="Close account modal" @click="$emit('close')">
        <X :size="20" />
      </button>

      <template v-if="mode === 'seller'">
        <p class="eyebrow">Seller account</p>
        <h2>{{ sellerMode === "login" ? "Login to manage your store" : "Open a new seller account" }}</h2>
        <p class="review-notes">Seller changes to products, prices, discounts, publishing, and CSV listings are locked until login.</p>

        <div class="account-tabs">
          <button type="button" :class="{ active: sellerMode === 'login' }" @click="sellerMode = 'login'">Login</button>
          <button type="button" :class="{ active: sellerMode === 'register' }" @click="sellerMode = 'register'">Register seller</button>
        </div>

        <form v-if="sellerMode === 'login'" class="account-form" @submit.prevent="loginSeller">
          <label>
            <span>Seller email</span>
            <input v-model="form.email" type="email" autocomplete="email" required />
          </label>
          <label>
            <span>Login code</span>
            <input v-model="form.loginCode" type="password" autocomplete="current-password" required />
          </label>
          <p v-if="error" class="inline-error">{{ error }}</p>
          <button class="primary-button" type="submit" :disabled="loading">
            <LogIn :size="16" />
            {{ loading ? "Logging in..." : "Login seller account" }}
          </button>
        </form>

        <form v-else class="account-form" @submit.prevent="registerSeller">
          <label>
            <span>Store name</span>
            <input v-model="registerForm.name" type="text" required />
          </label>
          <label>
            <span>Seller email</span>
            <input v-model="registerForm.email" type="email" autocomplete="email" required />
          </label>
          <label>
            <span>City</span>
            <input v-model="registerForm.city" type="text" required />
          </label>
          <label>
            <span>Login code</span>
            <input v-model="registerForm.loginCode" type="password" autocomplete="new-password" required />
          </label>
          <p v-if="registerError" class="inline-error">{{ registerError }}</p>
          <button class="primary-button" type="submit" :disabled="registering">
            <Store :size="16" />
            {{ registering ? "Creating..." : "Create seller account" }}
          </button>
        </form>
      </template>

      <template v-else>
        <p class="eyebrow">User account</p>
        <h2>Buyer account</h2>
        <p class="review-notes">Buyer accounts are reserved for the future purchase flow. Visitors can browse and compare offers without logging in.</p>
      </template>
    </section>
  </div>
</template>
