<script setup>
import { reactive, ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import FilterBar from '@/components/ui/FilterBar.vue'
import EntityCard from '@/components/ui/EntityCard.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { fetchDrivers, fetchDriverClasses } from '@/api/drivers'

function todayIso() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

const loading = ref(false)
const error = ref('')
const drivers = ref([])
const total = ref(0)
const classes = ref([])
const router = useRouter()

function goCreate() {
  router.push({ name: 'driver-create' })
}

const filters = reactive({
  day: todayIso(),
  driver_class: '',
  experience_min: '',
  experience_max: '',
  age_min: '',
  age_max: '',
  status: 'active',
})

function resetFilters() {
  filters.day = todayIso()
  filters.driver_class = ''
  filters.experience_min = ''
  filters.experience_max = ''
  filters.age_min = ''
  filters.age_max = ''
  filters.status = 'active'
}

async function loadDrivers() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (filters.day) params.on_date = filters.day
    if (filters.status) params.status = filters.status
    if (filters.driver_class) params.driver_class = filters.driver_class
    if (filters.experience_min !== '') params.experience_min = filters.experience_min
    if (filters.experience_max !== '') params.experience_max = filters.experience_max
    if (filters.age_min !== '') params.age_min = filters.age_min
    if (filters.age_max !== '') params.age_max = filters.age_max

    const res = await fetchDrivers(params)
    drivers.value = Array.isArray(res?.results) ? res.results : []
    total.value = res?.count ?? 0
  } catch (e) {
    error.value = e.message
    drivers.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function statusOf(driver) {
  if (driver.is_downtime) return 'downtime'
  if (driver.termination_date && filters.day && driver.termination_date < filters.day) {
    return 'fired'
  }
  return 'active'
}

function statusBadge(driver) {
  const s = statusOf(driver)
  if (s === 'downtime') return { variant: 'warning', label: 'Неактивен' }
  if (s === 'fired') return { variant: 'neutral', label: 'Уволен' }
  return { variant: 'success', label: 'Работает' }
}

function driverRows(driver) {
  const rows = [
    { label: 'Возраст', value: `${driver.age} лет` },
    { label: 'Класс', value: driver.class_name },
    { label: 'Оклад', value: `${driver.salary} ₽` },
    { label: 'Стаж', value: `${driver.experience_years} лет` },
    { label: 'Принят', value: driver.hire_date },
  ]
  if (driver.termination_date) {
    rows.push({ label: 'Уволен', value: driver.termination_date })
  }
  return rows
}

watch(filters, loadDrivers, { deep: true })

onMounted(async () => {
  try {
    const classesRes = await fetchDriverClasses()
    classes.value = Array.isArray(classesRes?.results) ? classesRes.results : []
  } catch (e) {
    error.value = e.message
  }
  loadDrivers()
})
</script>

<template>
  <section class="drivers">
    <header class="drivers__header">
      <h1 class="drivers__title">Водители</h1>
      <BaseButton @click="goCreate">Добавить водителя</BaseButton>
    </header>

    <FilterBar title="Фильтры">
      <template #actions>
        <button class="drivers__reset" type="button" @click="resetFilters">
          Сбросить
        </button>
      </template>

      <label class="field">
        <span class="field__label">День</span>
        <input v-model="filters.day" class="field__input" type="date" />
      </label>

      <label class="field">
        <span class="field__label">Класс</span>
        <select v-model="filters.driver_class" class="field__input">
          <option value="">Все</option>
          <option v-for="c in classes" :key="c.id" :value="c.id">
            {{ c.class_name }}
          </option>
        </select>
      </label>

      <div class="field-group">
        <span class="field__label">Стаж</span>
        <div class="field-group__inputs">
          <input
              v-model.number="filters.experience_min"
              class="field__input field-group__input"
              type="number"
              min="0"
              placeholder="от"
          />
          <input
              v-model.number="filters.experience_max"
              class="field__input field-group__input"
              type="number"
              min="0"
              placeholder="до"
          />
        </div>
      </div>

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
            Работают
          </button>
          <button
              class="segmented__item"
              :class="{ 'segmented__item--active': filters.status === 'fired' }"
              type="button"
              @click="filters.status = 'fired'"
          >
            Уволены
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

    <div class="drivers__summary">
      <span class="drivers__count">Найдено {{ total }} водителей</span>
    </div>

    <p v-if="error" class="drivers__error">{{ error }}</p>
    <p v-else-if="loading" class="drivers__loading">Загрузка...</p>

    <div v-else class="drivers__grid">
      <EntityCard
          v-for="d in drivers"
          :key="d.id"
          :to="{ name: 'driver-detail', params: { id: d.id } }"
          :title="d.person_full_name"
          :status="statusBadge(d)"
          :rows="driverRows(d)"
          :faded="statusOf(d) === 'fired'"
      />
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.drivers__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: $gap-md;
}

.drivers__title {
  margin: 0;
  font-size: $font-size-xl;
}

.drivers__summary {
  display: flex;
  justify-content: flex-start;
  margin-bottom: $gap-md;
}

.drivers__count {
  color: $color-text-muted;
  font-size: $font-size-sm;
}

.drivers__reset {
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

.drivers__grid {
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

.drivers__error {
  color: $status-danger;
}

.drivers__loading {
  color: $color-text-muted;
}
</style>