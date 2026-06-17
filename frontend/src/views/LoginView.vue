<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "../stores/user";

const router = useRouter();
const store = useUserStore();

const username = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

const handleLogin = async () => {
  if (!username.value || !password.value) {
    error.value = "请输入用户名和密码";
    return;
  }

  loading.value = true;
  error.value = "";

  try {
    await store.login(username.value, password.value);
    router.push("/dashboard");
  } catch (err) {
    error.value = "登录失败，请检查用户名或密码";
  } finally {
    loading.value = false;
  }
};
</script>

<template>
  <div
    class="min-h-screen flex items-center justify-center bg-tech-dark px-4 sm:px-6 lg:px-8"
  >
    <div
      class="max-w-md w-full glass-panel p-8 space-y-8 relative overflow-hidden"
    >
      <!-- Decorative elements -->
      <div
        class="absolute -top-10 -right-10 w-32 h-32 bg-tech-cyan rounded-full mix-blend-screen filter blur-[50px] opacity-20"
      ></div>
      <div
        class="absolute -bottom-10 -left-10 w-32 h-32 bg-tech-blue rounded-full mix-blend-screen filter blur-[50px] opacity-20"
      ></div>

      <div>
        <h2
          class="mt-6 text-center text-3xl font-extrabold text-white tracking-tight"
        >
          NBA 数据管理系统
        </h2>
        <p class="mt-2 text-center text-sm text-slate-400">
          请输入您的凭证以访问管理面板
        </p>
      </div>

      <form class="mt-8 space-y-6" @submit.prevent="handleLogin">
        <div class="space-y-4 rounded-md shadow-sm">
          <div>
            <label for="username" class="sr-only">用户名</label>
            <input
              id="username"
              v-model="username"
              type="text"
              required
              class="glass-input"
              placeholder="用户名"
            />
          </div>
          <div>
            <label for="password" class="sr-only">密码</label>
            <input
              id="password"
              v-model="password"
              type="password"
              required
              class="glass-input"
              placeholder="密码"
            />
          </div>
        </div>

        <div
          v-if="error"
          class="text-red-400 text-sm text-center bg-red-900/20 py-2 rounded border border-red-500/30"
        >
          {{ error }}
        </div>

        <div>
          <button
            type="submit"
            :disabled="loading"
            class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white tech-button-primary focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-tech-cyan focus:ring-offset-tech-dark"
          >
            <span class="absolute left-0 inset-y-0 flex items-center pl-3">
              <!-- Lock icon -->
              <svg
                class="h-5 w-5 text-tech-cyan group-hover:text-white transition ease-in-out duration-150"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 20 20"
                fill="currentColor"
                aria-hidden="true"
              >
                <path
                  fill-rule="evenodd"
                  d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z"
                  clip-rule="evenodd"
                />
              </svg>
            </span>
            {{ loading ? "登录中..." : "登录系统" }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
