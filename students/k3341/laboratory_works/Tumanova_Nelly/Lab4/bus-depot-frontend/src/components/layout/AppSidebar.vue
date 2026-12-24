<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import busIcon from '@/assets/icons/bus.svg?raw'
import driverIcon from '@/assets/icons/driver.svg?raw'
import routeIcon from '@/assets/icons/route.svg?raw'
const profileIcon = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 4-6 8-6s8 2 8 6"/></svg>`
const logoutIcon = `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>`

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

function logout() {
  auth.logout()
  router.push({ name: 'login' })
}

const icons = {
  bus: busIcon,
  driver: driverIcon,
  route: routeIcon,
}

const items = [
  { name: 'buses', label: 'Автобусы', icon: 'bus', detail: ['bus-detail', 'bus-create'] },
  { name: 'drivers', label: 'Водители', icon: 'driver', detail: ['driver-detail', 'driver-create'] },
  { name: 'routes', label: 'Маршруты', icon: 'route', detail: ['route-detail', 'direction-detail'] },
]

function isActive(item) {
  return route.name === item.name || item.detail.includes(route.name)
}

const avatarUrl = computed(() => auth.user?.avatar || null)

const initials = computed(() => {
  const u = auth.user
  if (!u) return '?'
  const f = (u.first_name || '').trim()
  const l = (u.last_name || '').trim()
  const parts = [f, l].filter(Boolean)
  if (!parts.length) return (u.username || '?').slice(0, 2).toUpperCase()
  return parts.map((p) => p[0].toUpperCase()).join('')
})
</script>

<template>
  <aside class="sidebar">
    <nav class="sidebar__nav">
      <RouterLink
          v-for="item in items"
          :key="item.name"
          :to="{ name: item.name }"
          class="sidebar__item"
          :class="{ 'sidebar__item--active': isActive(item) }"
          :title="item.label"
      >
        <span class="sidebar__icon" v-html="icons[item.icon]" />
      </RouterLink>
    </nav>

    <RouterLink
        :to="{ name: 'profile' }"
        class="sidebar__avatar"
        title="Профиль"
    >
      <img
          v-if="avatarUrl"
          :src="avatarUrl"
          :alt="auth.user?.username"
          class="sidebar__avatar-img"
      />
      <span v-else class="sidebar__avatar-initials">{{ initials }}</span>
    </RouterLink>
  </aside>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.sidebar {
  position: sticky;
  top: 0;
  align-self: flex-start;
  width: $sidebar-width;
  height: 100vh;
  background: $color-bg;
  border-right: 1px solid $color-border;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: $gap-sm 0;
}

.sidebar__nav {
  display: flex;
  flex-direction: column;
  gap: $gap-sm;
  align-items: center;
}

.sidebar__avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  overflow: hidden;
  border: 1px solid $color-border;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto $gap-sm;
  background: $color-bg-soft;
  color: $color-text;
  font-size: $font-size-sm;
  font-weight: 600;

  &:hover {
    border-color: $color-text;
  }
}

.sidebar__avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.sidebar__avatar-initials {
  line-height: 1;
}

.sidebar__item {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: $radius-md;
  color: $color-text-muted;
  transition: background 0.15s, color 0.15s;

  &:hover {
    background: $color-bg-hover;
    color: $color-text;
  }

  &--active {
    background: $color-text;
    color: $color-text-inverse;
  }
}

.sidebar__icon {
  display: flex;
  width: 33px;
  height: 33px;

  :deep(svg) {
    width: 100%;
    height: 100%;
  }
}

.sidebar__footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: $gap-sm;
  padding-bottom: $gap-sm;
}
</style>