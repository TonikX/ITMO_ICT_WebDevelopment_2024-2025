<script setup>
defineProps({
  variant: { type: String, default: 'primary' },
  type: { type: String, default: 'button' },
  disabled: { type: Boolean, default: false },
})
</script>

<template>
  <button
      :type="type"
      :disabled="disabled"
      class="btn"
      :class="`btn--${variant}`"
  >
    <slot />
  </button>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.btn {
  padding: 8px 14px;
  border-radius: $radius-sm;
  font-size: $font-size-sm;
  font-weight: 600;
  cursor: pointer;
  border: 1px solid transparent;
  transition: background 0.15s, color 0.15s, border-color 0.15s;

  &--primary {
    background: $color-bg;
    color: $color-text;
    border-color: $color-border;

    &:hover {
      background: $color-text;
      color: $color-bg;
      border-color: $color-text;
    }
  }

  &--secondary {
    background: $color-text;
    color: $color-text-inverse;
    border-color: $color-text;

    &:hover {
      background: $color-bg-hover;
      color: $color-text;
      border-color: $color-border;
    }
  }
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>