<script setup>
import { ref, onMounted } from "vue";
import api from "../api";

const players = ref([]);
const teams = ref([]);
const loading = ref(true);
const errorMessage = ref("");

const showModal = ref(false);
const modalMode = ref("add"); // 'add' or 'edit'
const showConfirmModal = ref(false);
const confirmDeleteId = ref(null);
const currentPlayer = ref({
  name: "",
  position: "PG",
  points_per_game: 0,
  rebounds_per_game: 0,
  assists_per_game: 0,
  team_id: null,
});

const positions = ["PG", "SG", "SF", "PF", "C"];

const fetchPlayers = async () => {
  loading.value = true;
  try {
    const res = await api.get("/players");
    players.value = res.data;
  } catch (error) {
    console.error("Failed to fetch players:", error);
  } finally {
    loading.value = false;
  }
};

const fetchTeams = async () => {
  try {
    const res = await api.get("/teams");
    teams.value = res.data;
  } catch (error) {
    console.error("Failed to fetch teams", error);
  }
};

const openAddModal = () => {
  modalMode.value = "add";
  currentPlayer.value = {
    name: "",
    position: "PG",
    points_per_game: 0,
    rebounds_per_game: 0,
    assists_per_game: 0,
    team_id: teams.value.length > 0 ? teams.value[0].id : null,
  };
  showModal.value = true;
};

const openEditModal = (player) => {
  modalMode.value = "edit";
  currentPlayer.value = {
    ...player,
    team_id: player.team_id,
  };
  showModal.value = true;
};

const openConfirmDelete = (id) => {
  confirmDeleteId.value = id;
  showConfirmModal.value = true;
};

const confirmDelete = async () => {
  try {
    await api.delete(`/players/${confirmDeleteId.value}`);
    fetchPlayers();
  } catch (error) {
    console.error("Delete failed", error);
    errorMessage.value =
      error.response?.data?.detail || "删除球员失败，请稍后重试";
    setTimeout(() => (errorMessage.value = ""), 3000);
  } finally {
    showConfirmModal.value = false;
    confirmDeleteId.value = null;
  }
};

const cancelDelete = () => {
  showConfirmModal.value = false;
  confirmDeleteId.value = null;
};

const savePlayer = async () => {
  try {
    // Format numeric bounds
    const payload = {
      ...currentPlayer.value,
      points_per_game: parseFloat(currentPlayer.value.points_per_game) || 0,
      rebounds_per_game: parseFloat(currentPlayer.value.rebounds_per_game) || 0,
      assists_per_game: parseFloat(currentPlayer.value.assists_per_game) || 0,
    };

    if (modalMode.value === "add") {
      await api.post("/players", payload);
    } else {
      await api.put(`/players/${currentPlayer.value.id}`, payload);
    }
    showModal.value = false;
    fetchPlayers();
  } catch (error) {
    console.error("Save failed", error);
    errorMessage.value =
      error.response?.data?.detail || "保存球员失败，请稍后重试";
    setTimeout(() => (errorMessage.value = ""), 3000);
  }
};

onMounted(() => {
  fetchTeams();
  fetchPlayers();
});
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-3xl font-bold text-white">球员管理</h1>
      <button
        @click="openAddModal"
        class="tech-button-primary flex items-center gap-2"
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          class="h-5 w-5"
          viewBox="0 0 20 20"
          fill="currentColor"
        >
          <path
            fill-rule="evenodd"
            d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z"
            clip-rule="evenodd"
          />
        </svg>
        添加球员
      </button>
    </div>

    <!-- Data Table -->
    <div class="glass-panel overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-tech-cyan animate-pulse">
        数据加载中...
      </div>
      <div
        v-else-if="players.length === 0"
        class="p-8 text-center text-slate-400"
      >
        暂无球员数据
      </div>
      <table v-else class="min-w-full divide-y divide-tech-border/30">
        <thead class="bg-slate-800/30">
          <tr>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              姓名
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              位置
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              球队
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              场均得分 (PPG)
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              场均篮板 (RPG)
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              场均助攻 (APG)
            </th>
            <th
              scope="col"
              class="px-6 py-3 text-right text-xs font-medium text-slate-300 uppercase tracking-wider"
            >
              操作
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-tech-border/20 bg-slate-900/10">
          <tr
            v-for="player in players"
            :key="player.id"
            class="hover:bg-slate-800/20 transition-colors"
          >
            <td
              class="px-6 py-4 whitespace-nowrap text-sm font-medium text-white"
            >
              {{ player.name }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-slate-300">
              <span
                class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-tech-blue/20 text-tech-cyan"
              >
                {{ player.position }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-slate-300">
              {{ player.team ? player.team.name : "-" }}
            </td>
            <td
              class="px-6 py-4 whitespace-nowrap text-sm text-slate-300 font-mono"
            >
              {{ player.points_per_game }}
            </td>
            <td
              class="px-6 py-4 whitespace-nowrap text-sm text-slate-300 font-mono"
            >
              {{ player.rebounds_per_game }}
            </td>
            <td
              class="px-6 py-4 whitespace-nowrap text-sm text-slate-300 font-mono"
            >
              {{ player.assists_per_game }}
            </td>
            <td
              class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium"
            >
              <button
                @click="openEditModal(player)"
                class="text-tech-cyan hover:text-white mr-4 transition-colors"
              >
                编辑
              </button>
              <button
                @click="openConfirmDelete(player.id)"
                class="text-red-400 hover:text-red-300 transition-colors"
              >
                删除
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal -->
    <div
      v-if="showModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4"
    >
      <div
        class="fixed inset-0 bg-slate-900/80 backdrop-blur-sm"
        @click="showModal = false"
      ></div>
      <div
        class="glass-panel p-6 w-full max-w-md relative z-10 transform transition-all"
      >
        <h3 class="text-lg font-bold text-white mb-4">
          {{ modalMode === "add" ? "新增球员" : "编辑球员" }}
        </h3>
        <form @submit.prevent="savePlayer" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1"
              >姓名</label
            >
            <input
              v-model="currentPlayer.name"
              type="text"
              required
              placeholder="请输入球员姓名"
              class="glass-input"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1"
              >位置</label
            >
            <select v-model="currentPlayer.position" class="glass-input">
              <option
                v-for="pos in positions"
                :key="pos"
                :value="pos"
                class="bg-tech-dark text-white"
              >
                {{ pos }}
              </option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-1"
              >所属球队</label
            >
            <select v-model="currentPlayer.team_id" class="glass-input">
              <option :value="null" class="bg-tech-dark text-white">无</option>
              <option
                v-for="team in teams"
                :key="team.id"
                :value="team.id"
                class="bg-tech-dark text-white"
              >
                {{ team.name }} ({{ team.city }})
              </option>
            </select>
          </div>
          <div class="grid grid-cols-3 gap-4">
            <div>
              <label class="block text-sm font-medium text-slate-300 mb-1"
                >场均得分</label
              >
              <input
                v-model="currentPlayer.points_per_game"
                type="number"
                step="0.1"
                placeholder="请输入"
                class="glass-input"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-300 mb-1"
                >场均篮板</label
              >
              <input
                v-model="currentPlayer.rebounds_per_game"
                type="number"
                step="0.1"
                placeholder="请输入"
                class="glass-input"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-300 mb-1"
                >场均助攻</label
              >
              <input
                v-model="currentPlayer.assists_per_game"
                type="number"
                step="0.1"
                placeholder="请输入"
                class="glass-input"
              />
            </div>
          </div>
          <div class="mt-6 flex justify-end gap-3">
            <button
              type="button"
              @click="showModal = false"
              class="tech-button-outline"
            >
              取消
            </button>
            <button type="submit" class="tech-button-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Confirm Delete Modal -->
    <div
      v-if="showConfirmModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4"
    >
      <div
        class="fixed inset-0 bg-slate-900/80 backdrop-blur-sm"
        @click="cancelDelete"
      ></div>
      <div
        class="glass-panel p-6 w-full max-w-sm relative z-10 transform transition-all"
      >
        <div class="flex items-center gap-3 mb-4">
          <div class="flex-shrink-0 w-10 h-10 rounded-full bg-red-500/20 flex items-center justify-center">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h3 class="text-lg font-bold text-white">确认删除</h3>
        </div>
        <p class="text-slate-300 mb-6">确定要删除该球员吗？此操作无法撤销。</p>
        <div class="flex justify-end gap-3">
          <button
            @click="cancelDelete"
            class="tech-button-outline"
          >
            取消
          </button>
          <button
            @click="confirmDelete"
            class="px-4 py-2 rounded-lg bg-red-500/80 hover:bg-red-500 text-white font-medium transition-colors"
          >
            确定删除
          </button>
        </div>
      </div>
    </div>

    <!-- Error Toast -->
    <div
      v-if="errorMessage"
      class="fixed top-6 left-1/2 -translate-x-1/2 bg-red-500/90 text-white px-6 py-3 rounded-lg shadow-lg z-[200] flex items-center gap-2 transform transition-all"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="h-6 w-6"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
        />
      </svg>
      {{ errorMessage }}
    </div>
  </div>
</template>
