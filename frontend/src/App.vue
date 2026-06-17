<script setup></script>

<template>
  <div
    class="min-h-screen bg-tech-dark text-slate-200 font-sans selection:bg-tech-cyan selection:text-tech-dark"
  >
    <!-- Header/Navigation -->
    <header
      v-if="$route.path !== '/login'"
      class="glass-panel rounded-none border-x-0 border-t-0 border-b-tech-border/50 sticky top-0 z-50"
    >
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center gap-3">
            <div
              class="w-8 h-8 rounded-full bg-gradient-to-tr from-tech-blue to-tech-cyan flex items-center justify-center shadow-[0_0_10px_rgba(0,210,255,0.5)]"
            >
              <span class="text-white font-bold tracking-tighter text-sm"
                >NBA</span
              >
            </div>
            <span
              class="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-tech-cyan tracking-wide"
            >
              数据管理系统
            </span>
          </div>
          <nav class="flex gap-6">
            <router-link
              to="/dashboard"
              class="text-slate-300 hover:text-tech-cyan px-3 py-2 text-sm font-medium transition-colors"
              active-class="text-tech-cyan border-b-2 border-tech-cyan"
              >控制台</router-link
            >
            <router-link
              to="/players"
              class="text-slate-300 hover:text-tech-cyan px-3 py-2 text-sm font-medium transition-colors"
              active-class="text-tech-cyan border-b-2 border-tech-cyan"
              >球员管理</router-link
            >
            <router-link
              to="/teams"
              class="text-slate-300 hover:text-tech-cyan px-3 py-2 text-sm font-medium transition-colors"
              active-class="text-tech-cyan border-b-2 border-tech-cyan"
              >球队管理</router-link
            >
          </nav>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main
      :class="{
        'p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto': $route.path !== '/login',
      }"
    >
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<style>
.fade-enter-active,
.fade-leave-active {
  transition:
    opacity 0.3s ease,
    transform 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
