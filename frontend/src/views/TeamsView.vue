<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const teams = ref([])
const loading = ref(true)

const showModal = ref(false)
const modalMode = ref('add')
const errorMessage = ref('')
const showConfirmModal = ref(false)
const confirmDeleteId = ref(null)
const confirmDeletePlayerCount = ref(0)
const currentTeam = ref({
  name: '',
  city: '',
  championships: 0
})

const fetchTeams = async () => {
  loading.value = true
  try {
    const res = await api.get('/teams')
    teams.value = res.data
  } catch (error) {
    console.error('Failed to fetch teams', error)
  } finally {
    loading.value = false
  }
}

const openAddModal = () => {
  modalMode.value = 'add'
  currentTeam.value = {
    name: '',
    city: '',
    championships: 0
  }
  showModal.value = true
}

const openEditModal = (team) => {
  modalMode.value = 'edit'
  currentTeam.value = { ...team }
  showModal.value = true
}

const openConfirmDelete = async (id) => {
  confirmDeleteId.value = id
  try {
    const res = await api.get('/players')
    confirmDeletePlayerCount.value = res.data.filter(p => p.team_id === id).length
  } catch {
    confirmDeletePlayerCount.value = 0
  }
  showConfirmModal.value = true
}

const confirmDelete = async () => {
  try {
    const res = await api.delete(`/teams/${confirmDeleteId.value}`)
    errorMessage.value = ''
    fetchTeams()
  } catch (error) {
    console.error('Delete failed', error)
    errorMessage.value = error.response?.data?.detail || '删除球队失败，请稍后重试'
    setTimeout(() => errorMessage.value = '', 3000)
  } finally {
    showConfirmModal.value = false
    confirmDeleteId.value = null
  }
}

const cancelDelete = () => {
  showConfirmModal.value = false
  confirmDeleteId.value = null
}

const saveTeam = async () => {
  try {
    const payload = { ...currentTeam.value, championships: parseInt(currentTeam.value.championships) || 0 }
    if (modalMode.value === 'add') {
      await api.post('/teams', payload)
    } else {
      await api.put(`/teams/${currentTeam.value.id}`, payload)
    }
    showModal.value = false
    fetchTeams()
  } catch (error) {
    console.error('Save failed', error)
    errorMessage.value = error.response?.data?.detail || '保存球队失败，请稍后重试'
    setTimeout(() => errorMessage.value = '', 3000)
  }
}

onMounted(() => {
  fetchTeams()
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-3xl font-bold text-white">球队管理</h1>
      <button @click="openAddModal" class="tech-button-primary flex items-center gap-2">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clip-rule="evenodd" />
        </svg>
        添加球队
      </button>
    </div>

    <!-- Data Table -->
    <div class="glass-panel overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-tech-cyan animate-pulse">
        数据加载中...
      </div>
      <div v-else-if="teams.length === 0" class="p-8 text-center text-slate-400">
        暂无球队数据
      </div>
      <table v-else class="min-w-full divide-y divide-tech-border/30">
        <thead class="bg-slate-800/30">
          <tr>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">队名</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">所在城市</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">总冠军数</th>
            <th scope="col" class="px-6 py-3 text-right text-xs font-medium text-slate-300 uppercase tracking-wider">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-tech-border/20 bg-slate-900/10">
          <tr v-for="team in teams" :key="team.id" class="hover:bg-slate-800/20 transition-colors">
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">{{ team.name }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-slate-300">{{ team.city }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-slate-300 font-mono">
              <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-500/20 text-yellow-500 border border-yellow-500/30">
                <svg class="mr-1 h-3 w-3 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                {{ team.championships }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
              <button @click="openEditModal(team)" class="text-tech-cyan hover:text-white mr-4 transition-colors">编辑</button>
              <button @click="openConfirmDelete(team.id)" class="text-red-400 hover:text-red-300 transition-colors">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <div class="fixed inset-0 bg-slate-900/80 backdrop-blur-sm" @click="showModal = false"></div>
      <div class="glass-panel p-6 w-full max-w-md relative z-10 transform transition-all">
        <h3 class="text-lg font-bold text-white mb-4">{{ modalMode === 'add' ? '新增球队' : '编辑球队' }}</h3>
        <form @submit.prevent="saveTeam" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1">队名</label>
            <input v-model="currentTeam.name" type="text" required placeholder="请输入队名" class="glass-input" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1">所在城市</label>
            <input v-model="currentTeam.city" type="text" required placeholder="请输入所在城市" class="glass-input" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1">总冠军次数</label>
            <input v-model="currentTeam.championships" type="number" min="0" placeholder="请输入总冠军次数" class="glass-input" />
          </div>
          <div class="mt-6 flex justify-end gap-3">
            <button type="button" @click="showModal = false" class="tech-button-outline">取消</button>
            <button type="submit" class="tech-button-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Confirm Delete Modal -->
    <div v-if="showConfirmModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <div class="fixed inset-0 bg-slate-900/80 backdrop-blur-sm" @click="cancelDelete"></div>
      <div class="glass-panel p-6 w-full max-w-sm relative z-10 transform transition-all">
        <div class="flex items-center gap-3 mb-4">
          <div class="flex-shrink-0 w-10 h-10 rounded-full bg-red-500/20 flex items-center justify-center">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h3 class="text-lg font-bold text-white">确认删除</h3>
        </div>
        <p class="text-slate-300 mb-6">确定要删除该球队吗？<span v-if="confirmDeletePlayerCount > 0" class="text-red-400 font-semibold">该球队下有 {{ confirmDeletePlayerCount }} 名关联球员，删除后这些球员将被一并删除！</span><span v-else>该球队下没有关联球员。</span></p>
        <div class="flex justify-end gap-3">
          <button @click="cancelDelete" class="tech-button-outline">取消</button>
          <button @click="confirmDelete" class="px-4 py-2 rounded-lg bg-red-500/80 hover:bg-red-500 text-white font-medium transition-colors">确定删除</button>
        </div>
      </div>
    </div>

    <!-- Error Toast -->
    <div v-if="errorMessage" class="fixed top-6 left-1/2 -translate-x-1/2 bg-red-500/90 text-white px-6 py-3 rounded-lg shadow-lg z-[200] flex items-center gap-2 transform transition-all">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
      </svg>
      {{ errorMessage }}
    </div>
  </div>
</template>
