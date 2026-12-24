<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/ui/BaseButton.vue'

const router = useRouter()
const auth = useAuthStore()

const loading = ref(false)
const error = ref('')

const form = reactive({
  username: '',
  email: '',
  password: '',
  first_name: '',
  last_name: '',
})

async function submit() {
  loading.value = true
  error.value = ''
  try {
    await auth.register(form)
    router.push({ name: 'buses' })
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
      <h1 class="auth__title">Регистрация</h1>

      <div class="field">
        <label class="field__label" for="reg-username">Логин</label>
        <input id="reg-username" v-model.trim="form.username" class="field__input" required />
      </div>

      <div class="field">
        <label class="field__label" for="reg-email">Email</label>
        <input id="reg-email" v-model.trim="form.email" class="field__input" type="email" />
      </div>

      <div class="field">
        <label class="field__label" for="reg-first">Имя</label>
        <input id="reg-first" v-model.trim="form.first_name" class="field__input" />
      </div>

      <div class="field">
        <label class="field__label" for="reg-last">Фамилия</label>
        <input id="reg-last" v-model.trim="form.last_name" class="field__input" />
      </div>

      <div class="field">
        <label class="field__label" for="reg-password">Пароль</label>
        <input id="reg-password" v-model="form.password" class="field__input" type="password" required minlength="6" />
      </div>

      <p v-if="error" class="auth__error">{{ error }}</p>

      <BaseButton type="submit" :disabled="loading" variant="secondary">
        {{ loading ? 'Регистрация...' : 'Зарегистрироваться' }}
      </BaseButton>

      <p class="auth__link">
        Уже есть аккаунт?
        <RouterLink :to="{ name: 'login' }">Войти</RouterLink>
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