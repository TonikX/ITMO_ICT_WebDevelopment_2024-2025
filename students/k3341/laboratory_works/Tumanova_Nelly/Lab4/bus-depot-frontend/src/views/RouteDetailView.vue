<script setup>
import FlightFormModal from '@/components/FlightFormModal.vue'
import { updateFlight } from '@/api/operations'

const modalOpen = ref(false)
const modalDirection = ref(null)
const modalTime = ref('')
const modalFlight = ref(null)

const arrowDownIcon = `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>`

function openCreate(direction, time) {
  modalDirection.value = direction
  modalTime.value = time
  modalFlight.value = null
  modalOpen.value = true
}

function openEdit(flight) {
  modalDirection.value = null
  modalTime.value = ''
  modalFlight.value = flight
  modalOpen.value = true
}

function onSaved() {
  load()
}

async function onStatusChange(flight, status) {
  try {
    await updateFlight(flight.id, { status })
    flight.status = status
  } catch (e) {
    error.value = e.message
  }
}
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'

import StatusBadge from '@/components/ui/StatusBadge.vue'
import { fetchRouteDay } from '@/api/routes'

import EntityCard from '@/components/ui/EntityCard.vue'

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

const route = useRoute()
const routeId = computed(() => Number(route.params.id))

function todayIso() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

const selectedDay = ref(todayIso())
const loading = ref(false)
const error = ref('')
const data = ref(null)

const directions = computed(() => data.value?.directions || [])

function statusOf(f) {
  if (!f) return null
  if (f.status === 'done') return { variant: 'success', label: 'Выполнен' }
  if (f.status === 'cancelled') return { variant: 'danger', label: 'Отменён' }
  return { variant: 'neutral', label: 'Запланирован' }
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    data.value = await fetchRouteDay(routeId.value, selectedDay.value)
  } catch (e) {
    error.value = e.message
    data.value = null
  } finally {
    loading.value = false
  }
}

watch(selectedDay, load)
onMounted(load)
</script>

<template>
  <section class="route-detail">
    <header class="route-detail__header">
      <h1 class="route-detail__title">Маршрут {{ data?.name }}</h1>
      <input v-model="selectedDay" type="date" class="route-detail__date" />
    </header>

    <p v-if="error" class="route-detail__error">{{ error }}</p>
    <p v-else-if="loading" class="route-detail__loading">Загрузка...</p>

    <template v-else-if="data">
      <section class="route-section">
        <h2 class="route-section__title">Закреплённые автобусы</h2>

        <p v-if="!data.buses?.length" class="route-section__empty">Нет закреплённых автобусов</p>
        <div v-else class="route-buses">
          <EntityCard
              v-for="b in data.buses"
              :key="b.id"
              :to="{ name: 'bus-detail', params: { id: b.id } }"
              :title="`Автобус ${b.state_number}`"
              :status="busBadge(b)"
              :rows="busRows(b)"
              :faded="!b.is_active"
          />
        </div>
      </section>

      <h2 class="route-section__title route-section__title--spaced">Направления</h2>
      <div class="route-detail__grid">
        <div
            v-for="d in directions"
            :key="d.id"
            class="direction-column"
        >
          <RouterLink
              :to="{ name: 'direction-detail', params: { id: d.id } }"
              class="direction-card"
          >
            <h2 class="direction-card__title">{{ d.name }}</h2>
            <div class="direction-card__meta">
              <span>Остановок: {{ d.stops_count }}</span>
              <span>Протяжённость: {{ d.total_distance }} м</span>
              <span>Время маршрута: {{ d.total_time }} мин</span>
            </div>
          </RouterLink>

          <section class="schedule-card">
            <table class="schedule">
              <thead>
              <tr>
                <th class="schedule__col schedule__col--time">Расписание</th>
                <th class="schedule__col">Выезд</th>
              </tr>
              </thead>
              <tbody>
              <tr v-for="row in d.rows" :key="row.time" class="schedule__row">
                <td class="schedule__cell schedule__cell--time">
                  <div class="schedule__time">{{ row.time }}</div>
                  <div v-if="row.arrival_time" class="schedule__arrival">
                    прибытие ≈ {{ row.arrival_time }}
                  </div>
                </td>
                <td class="schedule__cell">
                  <div v-if="row.flight" class="flight-card">
                    <div class="flight-card__top">
                      <div class="status-select" :class="`status-select--${row.flight.status}`">
                        <select
                            class="status-select__native"
                            :value="row.flight.status"
                            @change="onStatusChange(row.flight, $event.target.value)"
                        >
                          <option value="planned">Запланирован</option>
                          <option value="done">Выполнен</option>
                          <option value="cancelled">Отменён</option>
                        </select>
                        <span class="status-select__arrow" v-html="arrowDownIcon" />
                      </div>

                      <button
                          class="flight-card__edit"
                          type="button"
                          @click.stop="openEdit(row.flight)"
                      >
                        Изменить
                      </button>
                    </div>

                    <div class="flight-card__row">
                      <span class="flight-card__label">Водитель</span>
                      <RouterLink
                          :to="{ name: 'driver-detail', params: { id: row.flight.driver } }"
                          class="flight-card__link"
                      >
                        {{ row.flight.driver_name || 'unknown' }}
                      </RouterLink>
                    </div>

                    <div class="flight-card__row">
                      <span class="flight-card__label">Номер автобуса</span>
                      <RouterLink
                          :to="{ name: 'bus-detail', params: { id: row.flight.bus } }"
                          class="flight-card__link"
                      >
                        {{ row.flight.bus_number || 'unknown' }}
                      </RouterLink>
                    </div>
                  </div>
                  <button
                      v-else
                      class="schedule__add"
                      type="button"
                      @click="openCreate(d, row.time)"
                  >
                    Добавить выезд
                  </button>
                </td>
              </tr>
              <tr v-if="!d.rows?.length">
                <td colspan="2" class="schedule__cell schedule__empty">
                  Нет расписания на этот день
                </td>
              </tr>
              </tbody>
            </table>
          </section>
        </div>
      </div>
    </template>
    <FlightFormModal
        :open="modalOpen"
        :direction="modalDirection"
        :date="selectedDay"
        :time="modalTime"
        :flight="modalFlight"
        @close="modalOpen = false"
        @saved="onSaved"
    />
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.flight-card__status {
  display: flex;
  align-items: center;
}

.flight-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $gap-sm;
}

.status-select {
  position: relative;
  display: inline-flex;
  align-items: center;
  border-radius: $radius-sm;
  font-size: $font-size-sm;
  font-weight: 500;
  padding: 2px 22px 2px 8px;
  border: none;

  &--planned {
    background: $status-neutral-bg;
    color: $status-neutral;
  }

  &--done {
    background: $status-success-bg;
    color: $status-success;
  }

  &--cancelled {
    background: $status-danger-bg;
    color: $status-danger;
  }
}

.status-select__native {
  appearance: none;
  border: none;
  background: transparent;
  color: inherit;
  font: inherit;
  cursor: pointer;
  padding: 0;
  margin: 0;

  option {
    color: $color-text;
    background: $color-bg;
  }
}

.status-select__arrow {
  position: absolute;
  right: 6px;
  display: flex;
  color: inherit;
  pointer-events: none;
  opacity: 0.7;
}

.flight-card__edit {
  border: none;
  background: none;
  padding: 0;
  font-size: $font-size-sm;
  color: $color-text-muted;
  cursor: pointer;
  white-space: nowrap;

  &:hover {
    color: $color-text;
    text-decoration: underline;
  }
}

.route-detail__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $gap-md;
  margin-bottom: $gap-md;
}

.route-detail__title {
  margin: 0;
  font-size: $font-size-xl;
}

.route-detail__date {
  padding: 6px 10px;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  background: $color-bg;
}

.route-detail__grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: $gap-lg;
  align-items: start;
}

.direction-column {
  display: flex;
  flex-direction: column;
  gap: $gap-md;
}

.direction-card {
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

.direction-card__title {
  margin: 0;
  font-size: $font-size-lg;
}

.direction-card__meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.schedule-card {
  padding: $gap-md;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
}

.schedule-card {
  padding: 0;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  overflow: hidden;
}

.schedule {
  width: 100%;
  border-collapse: collapse;
  font-size: $font-size-sm;
}

.schedule__col {
  padding: 8px 10px;
  background: $color-bg;
  border-bottom: 1px solid $color-border;
  text-align: left;
  color: $color-text;
  font-weight: 600;
  font-size: $font-size-sm;

  &--time {
    width: 40%;
    border-right: 1px solid $color-border;
  }
}

.schedule__cell {
  padding: 8px 10px;
  border-bottom: 1px solid $color-border;
  vertical-align: top;

  &--time {
    width: 40%;
    border-right: 1px solid $color-border;
  }
}

.schedule__row:last-child .schedule__cell {
  border-bottom: none;
}

.schedule__time {
  font-weight: 600;
}

.schedule__arrival {
  color: $color-text-muted;
  font-size: $font-size-sm;
}

.schedule__add {
  width: 100%;
  padding: 6px;
  border: 1px dashed $color-border;
  border-radius: $radius-sm;
  background: none;
  color: $color-text-muted;
  font-size: $font-size-sm;
  cursor: pointer;

  &:hover {
    background: $color-bg-hover;
    color: $color-text;
  }
}

.schedule__empty {
  color: $color-text-muted;
  text-align: center;
}

.flight-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.flight-card__row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: $gap-sm;
  font-size: $font-size-sm;
}

.flight-card__label {
  color: $color-text-muted;
}

.flight-card__link {
  font-weight: 500;
  text-align: right;

  &:hover {
    text-decoration: underline;
  }
}

.route-detail__error {
  color: $status-danger;
}

.route-detail__loading {
  color: $color-text-muted;
}

.route-section {
  margin-top: $gap-lg;
}

.route-section__title {
  margin: 0 0 $gap-md;
  font-size: $font-size-lg;
}

.route-section__title--spaced {
  margin-top: $gap-lg;
}

.route-section__empty {
  color: $color-text-muted;
}

.route-buses {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: $gap-md;
}
</style>