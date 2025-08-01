import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

import App from './App.vue'
import Overview from './components/Overview.vue'
import RiskIdentification from './components/RiskIdentification.vue'
import RiskAssessment from './components/RiskAssessment.vue'
import RiskResponse from './components/RiskResponse.vue'
import FileImport from './components/FileImport.vue'
import ReportGeneration from './components/ReportGeneration.vue'
import Visualization from './components/Visualization.vue'

const routes = [
  { path: '/', redirect: '/overview' },
  { path: '/overview', component: Overview },
  { path: '/identification', component: RiskIdentification },
  { path: '/assessment', component: RiskAssessment },
  { path: '/response', component: RiskResponse },
  { path: '/import', component: FileImport },
  { path: '/reports', component: ReportGeneration },
  { path: '/visualization', component: Visualization }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const app = createApp(App)

app.use(ElementPlus)
app.use(router)
app.mount('#app')
