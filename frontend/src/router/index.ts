import { createRouter, createWebHashHistory, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ProgramaView from '../views/ProgramaView.vue'
import TemasView from '../views/TemasView.vue'
import PracticaView from '../views/PracticaView.vue'
import SimulacroView from '../views/SimulacroView.vue'
import ProductivaView from '../views/ProductivaView.vue'
import ProgresoView from '../views/ProgresoView.vue'

export const router = createRouter({
  history: import.meta.env.VITE_STATIC === '1' ? createWebHashHistory() : createWebHistory(),
  routes: [
    { path: '/', component: HomeView },
    { path: '/programa/:track', component: ProgramaView, props: true },
    { path: '/temas', component: TemasView },
    { path: '/practica', component: PracticaView },
    { path: '/simulacro/:track/:parte', component: SimulacroView, props: true },
    { path: '/productiva/:track/:tipo', component: ProductivaView, props: true },
    { path: '/progreso', component: ProgresoView },
  ],
})
