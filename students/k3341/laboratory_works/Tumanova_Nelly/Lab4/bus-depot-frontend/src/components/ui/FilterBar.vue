<script setup>
defineProps({
  title: { type: String, default: '' },
})

defineEmits(['reset'])
</script>

<template>
  <section class="filter-bar">
    <header v-if="title || $slots.actions" class="filter-bar__header">
      <h2 v-if="title" class="filter-bar__title">{{ title }}</h2>
      <div class="filter-bar__actions">
        <slot name="actions" />
      </div>
    </header>
    <div class="filter-bar__fields">
      <slot />
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.filter-bar {
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  padding: $gap-md;
  margin-bottom: $gap-lg;
}

.filter-bar__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $gap-md;
}

.filter-bar__title {
  margin: 0;
  font-size: $font-size-lg;
}

.filter-bar__fields {
  display: flex;
  flex-wrap: wrap;
  gap: $gap-md;
  align-items: flex-end;
}
</style>