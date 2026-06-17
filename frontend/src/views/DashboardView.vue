<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import api from '../api'

const router = useRouter()
const store = useUserStore()

const stats = ref({
  totalPlayers: 0,
  totalTeams: 0
})

const fetchStats = async () => {
  try {
    const [playersRes, teamsRes] = await Promise.all([
      api.get('/players'),
      api.get('/teams')
    ])
    stats.value.totalPlayers = playersRes.data.length
    stats.value.totalTeams = teamsRes.data.length
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

const handleLogout = () => {
  store.logout()
  router.push('/login')
}

onMounted(() => {
  fetchStats()
})
</script>

<template>
  <div class="space-y-6 animate-fade-in">
    <div class="flex items-center justify-between">
      <h1 class="text-3xl font-bold text-white tracking-tight">控制台概览</h1>
      <button @click="handleLogout" class="tech-button-outline text-sm">
        退出登录
      </button>
    </div>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div class="glass-panel p-6 flex flex-col relative overflow-hidden group">
        <div class="absolute -right-4 -top-4 w-24 h-24 bg-tech-cyan/10 rounded-full blur-xl group-hover:bg-tech-cyan/20 transition-all duration-500"></div>
        <h3 class="text-sm font-medium text-slate-400 capitalize">注册球员总数</h3>
        <p class="mt-2 text-4xl font-extrabold text-white">{{ stats.totalPlayers }}</p>
        <div class="mt-4 flex items-center text-sm text-tech-cyan">
          <svg class="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
          </svg>
          实时数据
        </div>
      </div>
      
      <div class="glass-panel p-6 flex flex-col relative overflow-hidden group">
        <div class="absolute -right-4 -top-4 w-24 h-24 bg-tech-blue/10 rounded-full blur-xl group-hover:bg-tech-blue/20 transition-all duration-500"></div>
        <h3 class="text-sm font-medium text-slate-400 capitalize">收录球队总数</h3>
        <p class="mt-2 text-4xl font-extrabold text-white">{{ stats.totalTeams }}</p>
        <div class="mt-4 flex items-center text-sm text-tech-blue">
          <svg class="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
          </svg>
          实时数据
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="glass-panel p-6 mt-6">
      <h2 class="text-xl font-bold text-white mb-4">快捷操作</h2>
      <div class="flex gap-4">
        <router-link to="/players" class="tech-button-primary">管理球员</router-link>
        <router-link to="/teams" class="tech-button-outline">管理球队</router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.animate-fade-in {
  animation: fadeIn 0.5s ease-out forwards;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
