<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'

import { fetchRoutes } from '@/api/routes'

const loading = ref(false)
const error = ref('')
const routes = ref([])

async function loadRoutes() {
  loading.value = true
  error.value = ''
  try {
    const res = await fetchRoutes()
    routes.value = Array.isArray(res?.results) ? res.results : []
  } catch (e) {
    error.value = e.message
    routes.value = []
  } finally {
    loading.value = false
  }
}

onMounted(loadRoutes)
</script>

<template>
  <section class="routes">
    <header class="routes__header">
      <h1 class="routes__title">Маршруты</h1>
    </header>

    <p v-if="error" class="routes__error">{{ error }}</p>
    <p v-else-if="loading" class="routes__loading">Загрузка...</p>
    <p v-else-if="!routes.length" class="routes__empty">Маршруты не найдены</p>

    <div v-else class="routes__list">
      <RouterLink
          v-for="r in routes"
          :key="r.id"
          :to="{ name: 'route-detail', params: { id: r.id } }"
          class="route-card"
      >
        <header class="route-card__header">
          <h2 class="route-card__title">Маршрут {{ r.name }}</h2>
        </header>

        <ul class="route-card__directions">
          <li
              v-for="d in r.directions"
              :key="d.id"
              class="direction"
          >
            <span class="direction__name">Направление {{ d.name }}</span>
            <div class="direction__meta">
              <span>Остановок: {{ d.stops_count }}</span>
              <span>Протяжённость: {{ d.total_distance }}м</span>
              <span>Время маршрута: {{ d.total_time }} мин</span>
            </div>
          </li>
        </ul>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.routes__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: $gap-md;
}

.routes__title {
  margin: 0;
  font-size: $font-size-xl;
}

.routes__list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: $gap-md;
}

.route-card {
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
}

.route-card__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: $gap-sm;
}

.route-card__title {
  margin: 0;
  font-size: $font-size-lg;
  font-weight: 600;
}

.route-card__directions {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
}

.direction {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-top: $gap-sm;
  border-top: 1px solid $color-border;
}

.direction__name {
  font-size: $font-size-sm;
  font-weight: 600;
}

.direction__meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.routes__error {
  color: $status-danger;
}

.routes__empty,
.routes__loading {
  color: $color-text-muted;
}
</style>