import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { public: true } },
    { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { public: true } },
    { path: '/profile', name: 'profile', component: () => import('@/views/ProfileView.vue') },
    { path: '/', redirect: '/buses' },
    { path: '/buses', name: 'buses', component: () => import('@/views/BusesView.vue') },
    { path: '/buses/:id', name: 'bus-detail', component: () => import('@/views/BusDetailView.vue') },
    { path: '/drivers', name: 'drivers', component: () => import('@/views/DriversView.vue') },
    { path: '/drivers/:id', name: 'driver-detail', component: () => import('@/views/DriverDetailView.vue') },
    { path: '/routes', name: 'routes', component: () => import('@/views/RoutesView.vue') },
    { path: '/routes/:id', name: 'route-detail', component: () => import('@/views/RouteDetailView.vue') },
    { path: '/directions/:id', name: 'direction-detail', component: () => import('@/views/DirectionDetailView.vue') },
    { path: '/drivers/new', name: 'driver-create', component: () => import('@/views/DriverFormView.vue') },
    { path: '/buses/new', name: 'bus-create', component: () => import('@/views/BusFormView.vue') },
  ],
})

export default router