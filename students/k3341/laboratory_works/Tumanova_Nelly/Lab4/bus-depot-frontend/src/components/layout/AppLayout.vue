<script setup>
import AppSidebar from './AppSidebar.vue'
</script>

<template>
  <div class="layout">
    <AppSidebar />
    <main class="layout__content">
      <RouterView />
    </main>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.layout {
  display: flex;
  min-height: 100vh;
}

.layout__content {
  flex: 1;
  padding: $content-padding;
  max-width: $content-max-width;
  width: 100%;
  margin: 0 auto;
}
</style>