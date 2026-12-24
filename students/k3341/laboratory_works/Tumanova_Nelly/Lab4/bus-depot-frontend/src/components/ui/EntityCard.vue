<script setup>
import { RouterLink } from 'vue-router'
import StatusBadge from './StatusBadge.vue'

defineProps({
  to: { type: [String, Object], required: true },
  title: { type: String, required: true },
  status: {
    type: Object,
    default: null,
    // { variant: 'success' | 'warning' | 'danger' | 'neutral', label: '...' }
  },
  rows: {
    type: Array,
    default: () => [],
    // [{ label: 'Класс', value: '1 класс' }]
  },
  faded: { type: Boolean, default: false },
})
</script>

<template>
  <RouterLink :to="to" class="entity-card" :class="{ 'entity-card--faded': faded }">
    <header class="entity-card__header">
      <h3 class="entity-card__title">{{ title }}</h3>
      <StatusBadge v-if="status" :variant="status.variant">
        {{ status.label }}
      </StatusBadge>
    </header>

    <dl class="entity-card__meta">
      <div v-for="row in rows" :key="row.label" class="entity-card__row">
        <dt>{{ row.label }}</dt>
        <dd>{{ row.value }}</dd>
      </div>
    </dl>
  </RouterLink>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.entity-card {
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
  padding: $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  transition: box-shadow 0.15s, border-color 0.15s;

  &:hover {
    border-color: $color-text;
    box-shadow: $shadow-sm;
  }

  &--faded {
    opacity: 0.6;
  }
}

.entity-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $gap-sm;
}

.entity-card__title {
  margin: 0;
  font-size: $font-size-base;
  font-weight: 600;
}

.entity-card__meta {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.entity-card__row {
  display: flex;
  justify-content: space-between;
  font-size: $font-size-sm;

  dt {
    color: $color-text-muted;
  }

  dd {
    margin: 0;
    font-weight: 500;
  }
}
</style>