<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import arrowLeftIcon from '@/assets/icons/left.svg?raw'
import arrowRightIcon from '@/assets/icons/right.svg?raw'

const props = defineProps({
  flights: { type: Array, default: () => [] },
  selectedDay: { type: String, required: true },
  initialWeekStart: { type: String, default: '' },
  mode: {
    type: String,
    default: 'driver',
    validator: (v) => ['driver', 'bus'].includes(v),
  },
})

const emit = defineEmits(['select-day', 'week-change'])

function toIso(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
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

const weekStart = ref(props.initialWeekStart || weekStartOf(props.selectedDay))

watch(
    () => props.initialWeekStart,
    (val) => {
      if (val) weekStart.value = val
    },
)

const weekDays = computed(() =>
    Array.from({ length: 7 }, (_, i) => {
      const iso = addDays(weekStart.value, i)
      const d = new Date(iso)
      return {
        iso,
        label: d.toLocaleDateString('ru-RU', {
          weekday: 'short',
          day: 'numeric',
          month: 'short',
        }),
      }
    }),
)

const rangeLabel = computed(() => {
  const start = new Date(weekStart.value)
  const end = new Date(weekStart.value)
  end.setDate(start.getDate() + 6)
  const fmt = (d) =>
      d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })
  return ` ${fmt(start)} – ${fmt(end)} ${end.getFullYear()} `
})

const flightsByDay = computed(() => {
  const map = {}
  for (const f of props.flights) {
    const iso = typeof f.start_date === 'string'
        ? f.start_date.slice(0, 10)
        : f.date
    if (!map[iso]) map[iso] = []
    map[iso].push(f)
  }
  for (const key in map) {
    map[key].sort((a, b) => (a.start_time || '').localeCompare(b.start_time || ''))
  }
  return map
})

function shiftWeek(delta) {
  weekStart.value = addDays(weekStart.value, delta * 7)
  emit('week-change', { from: weekStart.value, to: addDays(weekStart.value, 6) })
}

function selectDay(iso) {
  emit('select-day', iso)
}

function flightTime(f) {
  const t = f.start_time || f.time || ''
  return t.slice(0, 5)
}

function flightTitle(f) {
  const parts = []
  if (f.direction_name || f.direction) parts.push(f.direction_name || f.direction)
  if (f.bus_number || f.bus) parts.push(f.bus_number || f.bus)
  return parts.join(' · ')
}

defineExpose({ weekStart })
</script>

<template>
  <div class="week-calendar">
    <div class="week-calendar__header">
      <button
          class="week-calendar__btn"
          type="button"
          title="Предыдущая неделя"
          v-html="arrowLeftIcon"
          @click="shiftWeek(-1)"
      />
      <span class="week-calendar__range"> {{ rangeLabel }} </span>
      <button
          class="week-calendar__btn"
          type="button"
          title="Следующая неделя"
          v-html="arrowRightIcon"
          @click="shiftWeek(1)"
      />
    </div>

    <div class="calendar">
      <div
          v-for="day in weekDays"
          :key="day.iso"
          class="calendar__day"
      >
        <button
            class="calendar__day-header"
            :class="{ 'calendar__day-header--selected': day.iso === selectedDay }"
            type="button"
            @click="selectDay(day.iso)"
        >
          {{ day.label }}
        </button>
        <ul class="calendar__flights">
          <li
              v-for="f in (flightsByDay[day.iso] || [])"
              :key="f.id"
              class="flight"
              :class="`flight--${f.status}`"
          >
            <div class="flight__time-row">
              <span class="flight__time">{{ flightTime(f) }}</span>
              <span class="flight__arrival">→ {{ f.arrival_time || 'unknown' }}</span>
            </div>

            <RouterLink
                :to="{ name: 'route-detail', params: { id: f.route_id } }"
                class="flight__title flight__link"
            >
              Маршрут {{ f.route_name }} ({{ f.direction_name }})
            </RouterLink>

            <RouterLink
                v-if="mode === 'driver'"
                :to="{ name: 'bus-detail', params: { id: f.bus_id } }"
                class="flight__sub flight__link"
            >
              Автобус {{ f.bus_number }}
            </RouterLink>

            <RouterLink
                v-else
                :to="{ name: 'driver-detail', params: { id: f.driver_id } }"
                class="flight__sub flight__link"
            >
              Водитель {{ f.driver_name }}
            </RouterLink>
          </li>
          <li v-if="!(flightsByDay[day.iso] || []).length" class="calendar__empty">
            Отсутствуют выезды
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.week-calendar__header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $gap-sm;
  margin-bottom: $gap-sm;
}

.week-calendar__range {
  font-size: $font-size-sm;
  color: $color-text;
  white-space: nowrap;
}

.week-calendar__btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  background: $color-bg;
  color: $color-text-muted;
  cursor: pointer;

  &:hover {
    background: $color-bg-hover;
    color: $color-text;
  }
}

.calendar {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  border: 1px solid $color-border;
  border-radius: $radius-lg;
  overflow: hidden;
  background: $color-bg;
}

.calendar__day {
  display: flex;
  flex-direction: column;
  min-height: 140px;
  border-right: 1px solid $color-border;

  &:last-child {
    border-right: none;
  }
}

.calendar__day-header {
  padding: 6px 8px;
  background: $color-bg;
  border: none;
  border-bottom: 1px solid $color-border;
  font-size: $font-size-sm;
  font-weight: 600;
  text-align: left;
  cursor: pointer;

  &:hover {
    background: $color-bg-hover;
  }

  &--selected {
    background: $color-text;
    color: $color-text-inverse;
    border-bottom-color: $color-text;

    &:hover {
      background: $color-text;
    }
  }
}

.calendar__flights {
  list-style: none;
  margin: 0;
  padding: 6px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}

.flight {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 6px;
  border-radius: $radius-sm;
  background: $color-bg-hover;
  font-size: $font-size-sm;
  color: $color-text;

  &--done {
    background: $status-success-bg;
  }

  &--cancelled {
    background: $status-danger-bg;
  }
}

.flight__link {
  color: inherit;
  text-decoration: none;

  &:hover {
    text-decoration: underline;
  }
}

.flight__time-row {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.flight__time {
  font-weight: 600;
}

.flight__arrival {
  color: $color-text-muted;
  font-size: $font-size-sm;
}

.flight__title {
  font-weight: 500;
  line-height: 1.3;
}

.flight__sub {
  color: $color-text-muted;
  font-size: $font-size-sm;
}

.calendar__empty {
  color: $color-text-muted;
  font-size: $font-size-sm;
  text-align: center;
}
</style>