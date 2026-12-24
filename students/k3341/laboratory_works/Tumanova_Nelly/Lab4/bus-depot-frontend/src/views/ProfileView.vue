<script setup>
import { useRouter } from 'vue-router'
import { reactive, ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { updateMe } from '@/api/auth'
import BaseButton from '@/components/ui/BaseButton.vue'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const error = ref('')
const saved = ref(false)

const form = reactive({
  email: '',
  first_name: '',
  last_name: '',
})

function logout() {
  auth.logout()
  router.push({ name: 'login' })
}

onMounted(async () => {
  if (!auth.user) {
    await auth.loadMe()
  }
  if (auth.user) {
    form.email = auth.user.email || ''
    form.first_name = auth.user.first_name || ''
    form.last_name = auth.user.last_name || ''
  }
})

async function submit() {
  loading.value = true
  error.value = ''
  saved.value = false
  try {
    const updated = await updateMe(form)
    auth.user = updated
    saved.value = true
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="profile">
    <header class="profile__header">
      <h1 class="profile__title">Профиль</h1>
      <BaseButton @click="logout">Выйти</BaseButton>
    </header>

    <form class="profile__card" @submit.prevent="submit">
      <div class="field">
        <span class="field__label">Логин</span>
        <span class="profile__value">{{ auth.user?.username }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="prof-email">Email</label>
        <input id="prof-email" v-model.trim="form.email" class="field__input" type="email" />
      </div>

      <div class="field">
        <label class="field__label" for="prof-first">Имя</label>
        <input id="prof-first" v-model.trim="form.first_name" class="field__input" />
      </div>

      <div class="field">
        <label class="field__label" for="prof-last">Фамилия</label>
        <input id="prof-last" v-model.trim="form.last_name" class="field__input" />
      </div>

      <p v-if="error" class="profile__error">{{ error }}</p>
      <p v-if="saved" class="profile__saved">Сохранено</p>

      <BaseButton type="submit" :disabled="loading" variant="secondary">
        {{ loading ? 'Сохранение...' : 'Сохранить' }}
      </BaseButton>
    </form>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.profile__title {
  margin: 0 0 $gap-md;
  font-size: $font-size-xl;
}

.profile__card {
  display: flex;
  flex-direction: column;
  gap: $gap-md;
  max-width: 480px;
  padding: $gap-lg;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
}

.profile__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: $gap-md;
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

.profile__value {
  font-weight: 500;
}

.profile__error {
  color: $status-danger;
  margin: 0;
}

.profile__saved {
  color: $status-success;
  margin: 0;
}
</style>