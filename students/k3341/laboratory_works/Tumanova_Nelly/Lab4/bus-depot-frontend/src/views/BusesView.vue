<script setup>
import { reactive, ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import FilterBar from '@/components/ui/FilterBar.vue'
import EntityCard from '@/components/ui/EntityCard.vue'
import { fetchBuses, fetchBusTypes } from '@/api/buses'

function todayIso() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

const loading = ref(false)
const error = ref('')
const buses = ref([])
const total = ref(0)
const types = ref([])
const router = useRouter()

const filters = reactive({
  day: todayIso(),
  bus_type: '',
  age_min: '',
  age_max: '',
  status: 'active',
})

function resetFilters() {
  filters.day = todayIso()
  filters.bus_type = ''
  filters.age_min = ''
  filters.age_max = ''
  filters.status = 'active'
}

async function loadBuses() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (filters.day) params.on_date = filters.day
    if (filters.status) params.status = filters.status
    if (filters.bus_type) params.bus_type = filters.bus_type
    if (filters.age_min !== '') params.age_min = filters.age_min
    if (filters.age_max !== '') params.age_max = filters.age_max

    const res = await fetchBuses(params)
    buses.value = Array.isArray(res?.results) ? res.results : []
    total.value = res?.count ?? 0
  } catch (e) {
    error.value = e.message
    buses.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function statusOf(bus) {
  if (bus.is_downtime) return 'downtime'
  if (!bus.is_active) return 'fired'
  if (bus.decommission_date && filters.day && bus.decommission_date <= filters.day) {
    return 'fired'
  }
  return 'active'
}

function statusBadge(bus) {
  const s = statusOf(bus)
  if (s === 'downtime') return { variant: 'warning', label: 'Неактивен' }
  if (s === 'fired') return { variant: 'neutral', label: 'Списан' }
  return { variant: 'success', label: 'Работает' }
}

function busRows(bus) {
  const rows = [
    { label: 'Тип', value: bus.type_name },
    { label: 'С даты выпуска', value: `${bus.age} лет` },
    { label: 'Выпуск', value: bus.manufacture_date },
  ]
  if (bus.decommission_date) {
    rows.push({ label: 'Списан', value: bus.decommission_date })
  }
  return rows
}

function goCreate() {
  router.push({ name: 'bus-create' })
}

watch(filters, loadBuses, { deep: true })

onMounted(async () => {
  try {
    const typesRes = await fetchBusTypes()
    types.value = Array.isArray(typesRes?.results) ? typesRes.results : []
  } catch (e) {
    error.value = e.message
  }
  loadBuses()
})
</script>

<template>
  <section class="buses">
    <header class="buses__header">
      <h1 class="buses__title">Автобусы</h1>
      <BaseButton @click="goCreate">Добавить автобус</BaseButton>
    </header>

    <FilterBar title="Фильтры">
      <template #actions>
        <button class="buses__reset" type="button" @click="resetFilters">
          Сбросить
        </button>
      </template>

      <label class="field">
        <span class="field__label">День</span>
        <input v-model="filters.day" class="field__input" type="date" />
      </label>

      <label class="field">
        <span class="field__label">Тип</span>
        <select v-model="filters.bus_type" class="field__input">
          <option value="">Все</option>
          <option v-for="t in types" :key="t.id" :value="t.id">
            {{ t.name }}
          </option>
        </select>
      </label>

      <div class="field-group">
        <span class="field__label">Возраст</span>
        <div class="field-group__inputs">
          <input
              v-model.number="filters.age_min"
              class="field__input field-group__input"
              type="number"
              min="0"
              placeholder="от"
          />
          <input
              v-model.number="filters.age_max"
              class="field__input field-group__input"
              type="number"
              min="0"
              placeholder="до"
          />
        </div>
      </div>

      <div class="field-group">
        <span class="field__label">Статус</span>
        <div class="segmented">
          <button
              class="segmented__item"
              :class="{ 'segmented__item--active': filters.status === 'active' }"
              type="button"
              @click="filters.status = 'active'"
          >
            Активные
          </button>
          <button
              class="segmented__item"
              :class="{ 'segmented__item--active': filters.status === 'fired' }"
              type="button"
              @click="filters.status = 'fired'"
          >
            Списанные
          </button>
          <button
              class="segmented__item"
              :class="{ 'segmented__item--active': filters.status === 'all' }"
              type="button"
              @click="filters.status = 'all'"
          >
            Все
          </button>
        </div>
      </div>
    </FilterBar>

    <div class="buses__summary">
      <span class="buses__count">Найдено {{ total }} автобусов</span>
    </div>

    <p v-if="error" class="buses__error">{{ error }}</p>
    <p v-else-if="loading" class="buses__loading">Загрузка...</p>

    <div v-else class="buses__grid">
      <EntityCard
          v-for="b in buses"
          :key="b.id"
          :to="{ name: 'bus-detail', params: { id: b.id } }"
          :title="`Автобус ${b.state_number}`"
          :status="statusBadge(b)"
          :rows="busRows(b)"
          :faded="statusOf(b) === 'fired'"
      />
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.buses__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: $gap-md;
}

.buses__title {
  margin: 0;
  font-size: $font-size-xl;
}

.buses__summary {
  display: flex;
  justify-content: flex-start;
  margin-bottom: $gap-md;
}

.buses__count {
  color: $color-text-muted;
  font-size: $font-size-sm;
}

.buses__reset {
  background: none;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  padding: 4px 10px;
  color: $color-text-muted;
  cursor: pointer;

  &:hover {
    background: $color-bg-hover;
    color: $color-text;
  }
}

.buses__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: $gap-md;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.field-group__inputs {
  display: flex;
  align-items: center;
  gap: 6px;
}

.field-group__input {
  width: 70px;
}

.field__label {
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.field__input {
  padding: 6px 8px;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  font-size: $font-size-base;
  background: $color-bg;
  color: $color-text;

  &:focus {
    outline: 2px solid $color-text;
    outline-offset: -1px;
  }
}

.segmented {
  display: inline-flex;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  overflow: hidden;
}

.segmented__item {
  padding: 6px 10px;
  border: none;
  background: $color-bg;
  color: $color-text-muted;
  font-size: $font-size-sm;
  cursor: pointer;

  & + & {
    border-left: 1px solid $color-border;
  }

  &:hover {
    background: $color-bg-hover;
    color: $color-text;
  }

  &--active {
    background: $color-text;
    color: $color-text-inverse;
  }
}

.buses__error {
  color: $status-danger;
}

.buses__loading {
  color: $color-text-muted;
}
</style>