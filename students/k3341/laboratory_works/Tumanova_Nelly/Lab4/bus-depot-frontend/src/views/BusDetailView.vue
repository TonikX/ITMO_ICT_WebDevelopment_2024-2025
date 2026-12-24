<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'

import EntityCard from '@/components/ui/EntityCard.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import WeekCalendar from '@/components/ui/WeekCalendar.vue'
import { fetchBus } from '@/api/buses'
import { fetchFlights, fetchDriverBus } from '@/api/operations'

const route = useRoute()
const busId = computed(() => Number(route.params.id))

function toIso(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function todayIso() {
  return toIso(new Date())
}

function addDays(iso, days) {
  const d = new Date(iso)
  d.setDate(d.getDate() + days)
  return toIso(d)
}

function weekStartOf(iso) {
  const d = new Date(iso)
  const offset = (d.getDay() + 6) % 7
  d.setDate(d.getDate() - offset)
  return toIso(d)
}

const selectedDay = ref(todayIso())
const loading = ref(false)
const error = ref('')
const bus = ref(null)
const drivers = ref([])
const flights = ref([])

const initialWeekStart = computed(() => weekStartOf(selectedDay.value))

const statusInfo = computed(() => {
  if (!bus.value) return null
  if (bus.value.is_downtime) return { variant: 'warning', label: 'Неактивен' }
  if (!bus.value.is_active) return { variant: 'neutral', label: 'Списан' }
  return { variant: 'success', label: 'Работает' }
})

function driverBadge(driver) {
  if (driver.is_downtime) return { variant: 'warning', label: 'Неактивен' }
  if (driver.termination_date && driver.termination_date < selectedDay.value) {
    return { variant: 'neutral', label: 'Уволен' }
  }
  return { variant: 'success', label: 'Работает' }
}

function driverRows(driver) {
  const rows = [
    { label: 'Класс', value: driver.class_name },
    { label: 'Стаж', value: driver.experience_years },
    { label: 'Возраст', value: driver.age },
  ]
  if (driver.termination_date) {
    rows.push({ label: 'Уволен', value: driver.termination_date })
  }
  return rows
}

async function loadBusAndDrivers() {
  loading.value = true
  error.value = ''
  try {
    const [busRes, assignmentsRes] = await Promise.all([
      fetchBus(busId.value, { on_date: selectedDay.value }),
      fetchDriverBus({ bus: busId.value, on_date: selectedDay.value }),
    ])

    bus.value = busRes

    const list = Array.isArray(assignmentsRes?.results) ? assignmentsRes.results : []
    drivers.value = list
        .filter((a) => {
          if (!a.start_date) return false
          if (a.start_date > selectedDay.value) return false
          if (a.end_date && a.end_date < selectedDay.value) return false
          return true
        })
        .map((a) => a.driver_detail || a.driver)
        .filter(Boolean)
  } catch (e) {
    error.value = e.message
    bus.value = null
    drivers.value = []
  } finally {
    loading.value = false
  }
}

async function loadFlights(range) {
  try {
    const res = await fetchFlights({
      bus: busId.value,
      date_from: range.from,
      date_to: range.to,
    })
    flights.value = Array.isArray(res?.results) ? res.results : []
  } catch (e) {
    error.value = e.message
    flights.value = []
  }
}

function onWeekChange(range) {
  loadFlights(range)
}

function onSelectDay(iso) {
  selectedDay.value = iso
}

watch(selectedDay, loadBusAndDrivers)

onMounted(() => {
  loadBusAndDrivers()
  loadFlights({
    from: initialWeekStart.value,
    to: addDays(initialWeekStart.value, 6),
  })
})
</script>

<template>
  <section class="bus-detail">
    <p v-if="error" class="bus-detail__error">{{ error }}</p>
    <p v-else-if="loading" class="bus-detail__loading">Загрузка...</p>

    <template v-else-if="bus">
      <header class="bus-detail__header">
        <div class="bus-detail__title-wrap">
          <h1 class="bus-detail__title">Автобус {{ bus.state_number }}</h1>
          <StatusBadge :variant="statusInfo.variant">
            {{ statusInfo.label }}
          </StatusBadge>
        </div>
        <input v-model="selectedDay" type="date" class="bus-detail__date" />
      </header>

      <div class="bus-info">
        <div class="bus-info__col">
          <div class="bus-info__row">
            <span class="bus-info__label">Тип</span>
            <span>{{ bus.type_name }}</span>
          </div>
          <div class="bus-info__row">
            <span class="bus-info__label">Возраст</span>
            <span>{{ bus.age }} лет</span>
          </div>
        </div>

        <div class="bus-info__col">
          <div class="bus-info__row">
            <span class="bus-info__label">Вместимость</span>
            <span>{{ bus.type_capacity }}</span>
          </div>
          <div class="bus-info__row">
            <span class="bus-info__label">Сидячих мест</span>
            <span>{{ bus.type_seats_number }}</span>
          </div>
        </div>

        <div class="bus-info__col">
          <div class="bus-info__row">
            <span class="bus-info__label">Дата производства</span>
            <span>{{ bus.manufacture_date }}</span>
          </div>
          <div v-if="bus.decommission_date" class="bus-info__row">
            <span class="bus-info__label">Дата списания</span>
            <span>{{ bus.decommission_date }}</span>
          </div>
        </div>
      </div>

      <section class="bus-section">
        <h2 class="bus-section__title">Закрепленные водители</h2>

        <p v-if="!drivers.length" class="bus-section__empty">Нет закреплённых водителей</p>
        <div v-else class="bus-detail__grid">
          <EntityCard
              v-for="d in drivers"
              :key="d.id"
              :to="{ name: 'driver-detail', params: { id: d.id } }"
              :title="d.person_full_name"
              :status="driverBadge(d)"
              :rows="driverRows(d)"
              :faded="Boolean(d.termination_date && d.termination_date < selectedDay)"
          />
        </div>
      </section>

      <section class="bus-section">
        <h2 class="bus-section__title">Закрепленные маршруты</h2>

        <p v-if="!bus.routes_on_date?.length" class="bus-section__empty">Нет закреплённых маршрутов</p>
        <div v-else class="bus-routes">
          <RouterLink
              v-for="r in bus.routes_on_date"
              :key="r.id"
              :to="{ name: 'route-detail', params: { id: r.id } }"
              class="route-card"
          >
            <h3 class="route-card__title">Маршрут {{ r.name }}</h3>
            <div v-if="r.directions?.length" class="route-card__directions">
        <span v-for="d in r.directions" :key="d.id" class="route-card__direction">
          Направление {{ d.name }}
        </span>
            </div>
          </RouterLink>
        </div>
      </section>

      <section class="bus-section">
        <h2 class="bus-section__title">Расписание выездов</h2>
        <WeekCalendar
            :flights="flights"
            :selected-day="selectedDay"
            :initial-week-start="initialWeekStart"
            mode="bus"
            @select-day="onSelectDay"
            @week-change="onWeekChange"
        />
      </section>
    </template>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.bus-detail__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $gap-md;
  margin-bottom: $gap-md;
}

.bus-detail__title-wrap {
  display: flex;
  align-items: center;
  gap: $gap-sm;
}

.bus-detail__title {
  margin: 0;
  font-size: $font-size-xl;
}

.bus-detail__date {
  padding: 6px 10px;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  background: $color-bg;
}

.bus-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: $gap-md;
  padding: $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  margin-bottom: $gap-lg;
}

.bus-info__col {
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
}

.bus-info__row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.bus-info__label {
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.bus-section {
  margin-bottom: $gap-lg;
}

.bus-section__title {
  margin: 0 0 $gap-md;
  font-size: $font-size-lg;
}

.bus-detail__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: $gap-md;
}

.bus-section__empty {
  color: $color-text-muted;
}

.bus-detail__error {
  color: $status-danger;
}

.bus-detail__loading {
  color: $color-text-muted;
}

.bus-routes {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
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

.route-card__title {
  margin: 0;
  font-size: $font-size-base;
  font-weight: 600;
}

.route-card__directions {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.route-card__direction {
  line-height: 1.3;
}
</style>