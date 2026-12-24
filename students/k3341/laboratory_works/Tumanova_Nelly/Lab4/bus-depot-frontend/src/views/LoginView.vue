<script setup>
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/ui/BaseButton.vue'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const loading = ref(false)
const error = ref('')

const form = reactive({
  username: '',
  password: '',
})

async function submit() {
  loading.value = true
  error.value = ''
  try {
    await auth.login(form.username, form.password)
    router.push(route.query.redirect || { name: 'buses' })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="auth">
    <form class="auth__card" @submit.prevent="submit">
      <h1 class="auth__title">Вход</h1>

      <div class="field">
        <label class="field__label" for="login-username">Логин</label>
        <input id="login-username" v-model.trim="form.username" class="field__input" required />
      </div>

      <div class="field">
        <label class="field__label" for="login-password">Пароль</label>
        <input id="login-password" v-model="form.password" class="field__input" type="password" required />
      </div>

      <p v-if="error" class="auth__error">{{ error }}</p>

      <BaseButton type="submit" :disabled="loading" variant="secondary">
        {{ loading ? 'Вход...' : 'Войти' }}
      </BaseButton>

      <p class="auth__link">
        Нет аккаунта?
        <RouterLink :to="{ name: 'register' }">Зарегистрироваться</RouterLink>
      </p>
    </form>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.auth {
  display: flex;
  justify-content: center;
  padding-top: $gap-lg;
}

.auth__card {
  display: flex;
  flex-direction: column;
  gap: $gap-md;
  width: 100%;
  max-width: 360px;
  padding: $gap-lg;
  background: $color-bg;
  border: 1px solid $color-border;
  border-radius: $radius-lg;
}

.auth__title {
  margin: 0;
  font-size: $font-size-xl;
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

.auth__error {
  color: $status-danger;
  margin: 0;
}

.auth__link {
  margin: 0;
  font-size: $font-size-sm;
  color: $color-text-muted;
  text-align: center;

  a {
    color: $color-text;
    font-weight: 600;

    &:hover {
      text-decoration: underline;
    }
  }
}
</style>