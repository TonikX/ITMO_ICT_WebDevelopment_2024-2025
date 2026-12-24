<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'

import { fetchDirection } from '@/api/routes'

const route = useRoute()
const directionId = computed(() => Number(route.params.id))

const loading = ref(false)
const error = ref('')
const direction = ref(null)

const stops = computed(() =>
    (direction.value?.stops || []).slice().sort((a, b) => a.order_number - b.order_number),
)

const totalDuration = computed(() =>
    stops.value.reduce((sum, s) => sum + (s.duration_from_prev || 0), 0),
)

const totalDistance = computed(() =>
    stops.value.reduce((sum, s) => sum + (s.distance_from_prev || 0), 0),
)

const totalTime = computed(() => totalDuration.value + 3 * stops.value.length)

async function load() {
  loading.value = true
  error.value = ''
  try {
    direction.value = await fetchDirection(directionId.value)
  } catch (e) {
    error.value = e.message
    direction.value = null
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <section class="direction-detail">
    <p v-if="error" class="direction-detail__error">{{ error }}</p>
    <p v-else-if="loading" class="direction-detail__loading">Загрузка...</p>

    <template v-else-if="direction">
      <header class="direction-detail__header">
        <h1 class="direction-detail__title">
          Маршрут {{ direction.route_name }} ({{ direction.name }})
        </h1>
      </header>

      <div class="direction-detail__layout">
        <div class="route-line">
          <template v-for="(s, i) in stops" :key="s.id">
            <div class="route-line__stop">
              <div class="route-line__dot" />
              <div class="route-line__stop-name">{{ s.stop_name }}</div>
            </div>

            <div v-if="i < stops.length - 1" class="route-line__segment">
              <div class="route-line__line" />
              <div class="route-line__meta">
                <span class="route-line__info">
                  {{ stops[i + 1].duration_from_prev }} мин
                </span>
                <span class="route-line__info">
                  {{ stops[i + 1].distance_from_prev }}м
                </span>
              </div>
            </div>
          </template>
        </div>

        <aside class="direction-info">
          <h2 class="direction-info__title">Общая информация</h2>
          <div class="direction-info__row">
            <span class="direction-info__label">Остановок</span>
            <span>{{ stops.length }}</span>
          </div>
          <div class="direction-info__row">
            <span class="direction-info__label">Протяжённость</span>
            <span>{{ totalDistance }} м</span>
          </div>
          <div class="direction-info__row">
            <span class="direction-info__label">Время в пути</span>
            <span>{{ totalDuration }} мин</span>
          </div>
          <div class="direction-info__row">
            <span class="direction-info__label">С учётом стоянок</span>
            <span>{{ totalTime }} мин</span>
          </div>
        </aside>
      </div>
    </template>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.direction-detail__header {
  margin-bottom: $gap-lg;
}

.direction-detail__title {
  margin: 0;
  font-size: $font-size-xl;
}

.direction-detail__layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: $gap-lg;
  align-items: start;
}

.route-line {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  padding: $gap-lg $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
}

.route-line__stop {
  display: flex;
  align-items: center;
  gap: $gap-md;
}

.route-line__dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: $color-text;
  border: 3px solid $color-bg;
  box-shadow: 0 0 0 1px $color-text;
  flex-shrink: 0;
}

.route-line__stop-name {
  font-size: $font-size-base;
  font-weight: 600;
}

.route-line__segment {
  display: flex;
  align-items: center;
  gap: $gap-md;
  min-height: 40px;
  padding-left: 6px;
}

.route-line__line {
  width: 2px;
  height: 100%;
  min-height: 60px;
  background: $color-border;
}

.route-line__meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: $font-size-sm;
  color: $color-text-muted;
  white-space: nowrap;
  padding: $gap-md 0;
}

.route-line__info {
  color: $color-text-muted;
}

.direction-info {
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
  padding: $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
}

.direction-info__title {
  margin: 0 0 $gap-sm;
  font-size: $font-size-lg;
}

.direction-info__row {
  display: flex;
  justify-content: space-between;
  gap: $gap-sm;
  font-size: $font-size-sm;
}

.direction-info__label {
  color: $color-text-muted;
}

.direction-detail__error {
  color: $status-danger;
}

.direction-detail__loading {
  color: $color-text-muted;
}
</style>