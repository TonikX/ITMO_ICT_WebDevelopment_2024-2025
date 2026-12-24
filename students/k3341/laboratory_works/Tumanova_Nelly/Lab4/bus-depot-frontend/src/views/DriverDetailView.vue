<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'

import EntityCard from '@/components/ui/EntityCard.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import WeekCalendar from '@/components/ui/WeekCalendar.vue'
import { fetchDriver } from '@/api/drivers'
import { fetchBuses } from '@/api/buses'
import { fetchFlights } from '@/api/operations'

const route = useRoute()
const driverId = computed(() => Number(route.params.id))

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
const driver = ref(null)
const buses = ref([])
const flights = ref([])

const initialWeekStart = computed(() => weekStartOf(selectedDay.value))

function isDowntime() {
  return Boolean(driver.value?.is_downtime)
}

function isFired() {
  if (!driver.value?.termination_date) return false
  return driver.value.termination_date < selectedDay.value
}

const statusInfo = computed(() => {
  if (!driver.value) return null
  if (isDowntime()) return { variant: 'warning', label: 'Неактивен' }
  if (isFired()) return { variant: 'neutral', label: 'Уволен' }
  return { variant: 'success', label: 'Работает' }
})

function busBadge(bus) {
  if (bus.is_downtime) return { variant: 'warning', label: 'Неактивен' }
  if (!bus.is_active) return { variant: 'neutral', label: 'Списан' }
  return { variant: 'success', label: 'Работает' }
}

function busRows(bus) {
  const rows = [
    { label: 'Тип', value: bus.type_name },
    { label: 'Выпуск', value: bus.manufacture_date },
    { label: 'Возраст', value: `${bus.age} лет` },
  ]
  if (bus.decommission_date) {
    rows.push({ label: 'Списан', value: bus.decommission_date })
  }
  return rows
}

async function loadDriverAndBuses() {
  loading.value = true
  error.value = ''
  try {
    const [driverRes, busesRes] = await Promise.all([
      fetchDriver(driverId.value, { on_date: selectedDay.value }),
      fetchBuses({
        driver: driverId.value,
        on_date: selectedDay.value,
        status: 'all',
      }),
    ])
    driver.value = driverRes
    buses.value = Array.isArray(busesRes?.results) ? busesRes.results : []
  } catch (e) {
    error.value = e.message
    driver.value = null
    buses.value = []
  } finally {
    loading.value = false
  }
}

async function loadFlights(range) {
  try {
    const res = await fetchFlights({
      driver: driverId.value,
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

watch(selectedDay, loadDriverAndBuses)

onMounted(() => {
  loadDriverAndBuses()
  loadFlights({
    from: initialWeekStart.value,
    to: addDays(initialWeekStart.value, 6),
  })
})
</script>

<template>
  <section class="driver-detail">
    <p v-if="error" class="driver-detail__error">{{ error }}</p>
    <p v-else-if="loading" class="driver-detail__loading">Загрузка...</p>

    <template v-else-if="driver">
      <header class="driver-detail__header">
        <div class="driver-detail__title-wrap">
          <h1 class="driver-detail__title">{{ driver.person_full_name }}</h1>
          <StatusBadge :variant="statusInfo.variant">
            {{ statusInfo.label }}
          </StatusBadge>
        </div>
        <input v-model="selectedDay" type="date" class="driver-detail__date" />
      </header>

      <div class="driver-info">
        <div class="driver-info__col">
          <div class="driver-info__row">
            <span class="driver-info__label">Дата рождения</span>
            <span>{{ driver.person_birth_date }}</span>
          </div>
          <div class="driver-info__row">
            <span class="driver-info__label">Возраст</span>
            <span>{{ driver.age }}</span>
          </div>
        </div>

        <div class="driver-info__col">
          <div class="driver-info__row">
            <span class="driver-info__label">Дата приёма</span>
            <span>{{ driver.hire_date }}</span>
          </div>
          <div v-if="driver.termination_date" class="driver-info__row">
            <span class="driver-info__label">Дата увольнения</span>
            <span>{{ driver.termination_date }}</span>
          </div>
        </div>

        <div class="driver-info__col">
          <div class="driver-info__row">
            <span class="driver-info__label">Класс</span>
            <span>{{ driver.class_name }}</span>
          </div>
          <div class="driver-info__row">
            <span class="driver-info__label">Стаж</span>
            <span>{{ driver.experience_years }} лет</span>
          </div>
        </div>

        <div class="driver-info__col">
          <div class="driver-info__row">
            <span class="driver-info__label">Оклад</span>
            <span>{{ driver.salary }} ₽</span>
          </div>
        </div>
      </div>

      <section class="driver-section">
        <h2 class="driver-section__title">Закрепленные автобусы</h2>

        <p v-if="!buses.length" class="driver-section__empty">Нет закреплённых автобусов</p>
        <div v-else class="driver-detail__grid">
          <EntityCard
              v-for="b in buses"
              :key="b.id"
              :to="{ name: 'bus-detail', params: { id: b.id } }"
              :title="`Автобус ${b.state_number}`"
              :status="busBadge(b)"
              :rows="busRows(b)"
              :faded="!b.is_active"
          />
        </div>
      </section>

      <section class="driver-section">
        <h2 class="driver-section__title">Расписание выездов</h2>
        <WeekCalendar
            :flights="flights"
            :selected-day="selectedDay"
            :initial-week-start="initialWeekStart"
            mode="driver"
            @select-day="onSelectDay"
            @week-change="onWeekChange"
        />
      </section>
    </template>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.driver-detail__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $gap-md;
  margin-bottom: $gap-md;
}

.driver-detail__title-wrap {
  display: flex;
  align-items: center;
  gap: $gap-sm;
}

.driver-detail__title {
  margin: 0;
  font-size: $font-size-xl;
}

.driver-detail__date {
  padding: 6px 10px;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  background: $color-bg;
}

.driver-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: $gap-md;
  padding: $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  margin-bottom: $gap-lg;
}

.driver-info__col {
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
}

.driver-info__row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.driver-info__label {
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.driver-section {
  margin-bottom: $gap-lg;
}

.driver-section__title {
  margin: 0 0 $gap-md;
  font-size: $font-size-lg;
}

.driver-detail__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: $gap-md;
}

.driver-section__empty {
  color: $color-text-muted;
}

.driver-detail__error {
  color: $status-danger;
}

.driver-detail__loading {
  color: $color-text-muted;
}
</style>