<template>
  <TopBar />
  <router-view />
  <div class="toast" :class="{ show: store.toastVisible }">{{ store.toastText }}</div>
</template>

<script setup>
import TopBar from './components/TopBar.vue'
import { store } from './store'
</script>
