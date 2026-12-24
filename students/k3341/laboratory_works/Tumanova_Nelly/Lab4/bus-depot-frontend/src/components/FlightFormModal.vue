<script setup>
import { reactive, ref, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { fetchDrivers } from '@/api/drivers'
import { fetchBuses } from '@/api/buses'
import { createFlight, updateFlight } from '@/api/operations'

const props = defineProps({
  open: { type: Boolean, default: false },
  direction: { type: Object, default: null },
  date: { type: String, default: '' },
  time: { type: String, default: '' },
  flight: { type: Object, default: null },
})

const emit = defineEmits(['close', 'saved'])

const loading = ref(false)
const error = ref('')
const drivers = ref([])
const buses = ref([])

const form = reactive({
  direction: '',
  driver: '',
  bus: '',
  start_date: '',
  start_time: '',
})

async function loadOptions() {
  try {
    const [driversRes, busesRes] = await Promise.all([
      fetchDrivers({ status: 'active', on_date: props.date }),
      fetchBuses({ status: 'active', on_date: props.date }),
    ])
    drivers.value = Array.isArray(driversRes?.results) ? driversRes.results : []
    buses.value = Array.isArray(busesRes?.results) ? busesRes.results : []
  } catch (e) {
    error.value = e.message
  }
}

function initForm() {
  if (props.flight) {
    form.direction = props.flight.direction
    form.driver = props.flight.driver
    form.bus = props.flight.bus
    form.start_date = props.flight.start_date
    form.start_time = props.flight.start_time?.slice(0, 5) || ''
  } else {
    form.direction = props.direction?.id || ''
    form.driver = ''
    form.bus = ''
    form.start_date = props.date
    form.start_time = props.time
  }
}

watch(
    () => props.open,
    (val) => {
      if (val) {
        error.value = ''
        initForm()
        loadOptions()
      }
    },
)

async function submit() {
  loading.value = true
  error.value = ''
  try {
    const payload = {
      direction: form.direction,
      driver: form.driver,
      bus: form.bus,
      start_date: form.start_date,
      start_time: form.start_time.length === 5 ? `${form.start_time}:00` : form.start_time,
    }
    if (props.flight) {
      await updateFlight(props.flight.id, payload)
    } else {
      await createFlight(payload)
    }
    emit('saved')
    emit('close')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div v-if="open" class="modal" @click.self="emit('close')">
    <div class="modal__card">
      <header class="modal__header">
        <h2 class="modal__title">{{ flight ? 'Изменить выезд' : 'Добавить выезд' }}</h2>
        <button class="modal__close" type="button" @click="emit('close')">×</button>
      </header>

      <form class="modal__body" @submit.prevent="submit">
        <div class="field">
          <span class="field__label">Время</span>
          <span class="field__value">Выезд {{ form.start_date }} в {{ form.start_time }}</span>
        </div>

        <div class="field">
          <label class="field__label" for="fl-driver">Водитель</label>
          <select id="fl-driver" v-model="form.driver" class="field__input" required>
            <option v-for="d in drivers" :key="d.id" :value="d.id">
              {{ d.person_full_name }} ({{ d.class_name }})
            </option>
          </select>
        </div>

        <div class="field">
          <label class="field__label" for="fl-bus">Автобус</label>
          <select id="fl-bus" v-model="form.bus" class="field__input" required>
            <option v-for="b in buses" :key="b.id" :value="b.id">
              {{ b.state_number }} ({{ b.type_name }})
            </option>
          </select>
        </div>

        <p v-if="error" class="modal__error">{{ error }}</p>

        <div class="modal__actions">
          <BaseButton variant="secondary" type="button" @click="emit('close')">Отмена</BaseButton>
          <BaseButton type="submit" :disabled="loading">
            {{ loading ? 'Сохранение...' : 'Сохранить' }}
          </BaseButton>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: $gap-md;
}

.modal__card {
  width: 100%;
  max-width: 420px;
  background: $color-bg;
  border-radius: $radius-lg;
  border: 1px solid $color-border;
  overflow: hidden;
}

.modal__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $gap-md;
  border-bottom: 1px solid $color-border;
}

.modal__title {
  margin: 0;
  font-size: $font-size-lg;
}

.modal__close {
  width: 28px;
  height: 28px;
  border: none;
  background: none;
  font-size: 20px;
  cursor: pointer;
  color: $color-text-muted;

  &:hover {
    color: $color-text;
  }
}

.modal__body {
  display: flex;
  flex-direction: column;
  gap: $gap-md;
  padding: $gap-md;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.field__label {
  font-size: $font-size-sm;
  color: $color-text-muted;
}

.field__value {
  font-weight: 600;
}

.field__input {
  padding: 8px 10px;
  border: 1px solid $color-border;
  border-radius: $radius-sm;
  font-size: $font-size-base;
  background: $color-bg;
  color: $color-text;
}

.modal__actions {
  display: flex;
  justify-content: flex-end;
  gap: $gap-sm;
}

.modal__error {
  color: $status-danger;
  margin: 0;
}
</style>