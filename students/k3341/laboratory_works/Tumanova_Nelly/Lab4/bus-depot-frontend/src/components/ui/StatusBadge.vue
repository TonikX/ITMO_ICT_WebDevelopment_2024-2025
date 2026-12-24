<script setup>
defineProps({
  variant: {
    type: String,
    default: 'neutral',
    validator: (v) => ['success', 'warning', 'danger', 'neutral'].includes(v),
  },
})
</script>

<template>
  <span class="badge" :class="`badge--${variant}`">
    <slot />
  </span>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: $radius-sm;
  font-size: $font-size-sm;
  line-height: 1.4;
  white-space: nowrap;
}

.badge--success {
  color: $status-success;
  background: $status-success-bg;
}

.badge--warning {
  color: $status-warning;
  background: $status-warning-bg;
}

.badge--danger {
  color: $status-danger;
  background: $status-danger-bg;
}

.badge--neutral {
  color: $status-neutral;
  background: $status-neutral-bg;
}
</style>