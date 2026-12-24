<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import { fetchDriverClasses, fetchPersons, createDriver } from '@/api/drivers'

const router = useRouter()

const loading = ref(false)
const error = ref('')
const classes = ref([])
const persons = ref([])

const form = reactive({
  person: '',
  driver_class: '',
  hire_date: '',
})

async function loadData() {
  try {
    const [classesRes, personsRes] = await Promise.all([
      fetchDriverClasses(),
      fetchPersons(),
    ])
    classes.value = Array.isArray(classesRes?.results) ? classesRes.results : []
    persons.value = Array.isArray(personsRes?.results) ? personsRes.results : []
  } catch (e) {
    error.value = e.message
  }
}

async function submit() {
  loading.value = true
  error.value = ''
  try {
    await createDriver({
      person: form.person,
      driver_class: form.driver_class,
      hire_date: form.hire_date,
    })
    router.push({ name: 'drivers' })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function cancel() {
  router.push({ name: 'drivers' })
}

onMounted(loadData)
</script>

<template>
  <section class="driver-form">
    <header class="driver-form__header">
      <h1 class="driver-form__title">Добавить водителя</h1>
    </header>

    <form class="driver-form__card" @submit.prevent="submit">
      <div class="field">
        <label class="field__label" for="drv-person">Персона</label>
        <select id="drv-person" v-model="form.person" class="field__input" required>
          <option v-for="p in persons" :key="p.id" :value="p.id">
            {{ p.last_name }} {{ p.first_name }} {{ p.patronymic }}
          </option>
        </select>
      </div>

      <div class="field">
        <label class="field__label" for="drv-class">Класс</label>
        <select id="drv-class" v-model="form.driver_class" class="field__input" required>
          <option v-for="c in classes" :key="c.id" :value="c.id">
            {{ c.class_name }} ({{ c.base_salary }} ₽)
          </option>
        </select>
      </div>

      <div class="field">
        <label class="field__label" for="drv-hire">Дата приёма</label>
        <input
            id="drv-hire"
            v-model="form.hire_date"
            class="field__input"
            type="date"
            required
        />
      </div>

      <p v-if="error" class="driver-form__error">{{ error }}</p>

      <div class="driver-form__actions">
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

.driver-form__header {
  margin-bottom: $gap-md;
}

.driver-form__title {
  margin: 0;
  font-size: $font-size-xl;
}

.driver-form__card {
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

.driver-form__actions {
  display: flex;
  justify-content: flex-end;
  gap: $gap-sm;
}

.driver-form__error {
  color: $status-danger;
  margin: 0;
}
</style>