<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import { fetchBusTypes, createBus } from '@/api/buses'

const router = useRouter()

const loading = ref(false)
const error = ref('')
const types = ref([])

const form = reactive({
  type: '',
  state_number: '',
  manufacture_date: '',
})

function todayIso() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

async function loadTypes() {
  try {
    const res = await fetchBusTypes()
    types.value = Array.isArray(res?.results) ? res.results : []
  } catch (e) {
    error.value = e.message
  }
}

async function submit() {
  loading.value = true
  error.value = ''
  try {
    await createBus({
      type: form.type,
      state_number: form.state_number,
      manufacture_date: form.manufacture_date,
    })
    router.push({ name: 'buses' })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function cancel() {
  router.push({ name: 'buses' })
}

onMounted(loadTypes)
</script>

<template>
  <section class="bus-form">
    <header class="bus-form__header">
      <h1 class="bus-form__title">Добавить автобус</h1>
    </header>

    <form class="bus-form__card" @submit.prevent="submit">
      <div class="field">
        <label class="field__label" for="bus-type">Тип</label>
        <select id="bus-type" v-model="form.type" class="field__input" required>
          <option v-for="t in types" :key="t.id" :value="t.id">
            {{ t.name }} ({{ t.capacity }} мест, {{ t.seats_number }} сидячих)
          </option>
        </select>
      </div>

      <div class="field">
        <label class="field__label" for="bus-number">Госномер</label>
        <input
            id="bus-number"
            v-model.trim="form.state_number"
            class="field__input"
            type="text"
            placeholder="А001АА77"
            required
        />
      </div>

      <div class="field">
        <label class="field__label" for="bus-date">Дата производства</label>
        <input
            id="bus-date"
            v-model="form.manufacture_date"
            class="field__input"
            type="date"
            :max="todayIso()"
            required
        />
      </div>

      <p v-if="error" class="bus-form__error">{{ error }}</p>

      <div class="bus-form__actions">
        <BaseButton variant="secondary" type="button" @click="cancel">
          Отмена
        </BaseButton>
        <BaseButton type="submit" :disabled="loading">
          {{ loading ? 'Сохранение...' : 'Сохранить' }}
        </BaseButton>
      </div>
    </form>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.bus-form__header {
  margin-bottom: $gap-md;
}

.bus-form__title {
  margin: 0;
  font-size: $font-size-xl;
}

.bus-form__card {
  display: flex;
  flex-direction: column;
  gap: $gap-md;
  max-width: 480px;
  padding: $gap-lg;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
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

.field__input {
  padding: 8px 10px;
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

.checkbox {
  display: flex;
  align-items: center;
  gap: $gap-sm;
  font-size: $font-size-sm;
  cursor: pointer;
}

.bus-form__actions {
  display: flex;
  justify-content: flex-end;
  gap: $gap-sm;
}

.bus-form__error {
  color: $status-danger;
  margin: 0;
}
</style>