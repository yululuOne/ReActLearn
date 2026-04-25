<template>
  <div class="page">
    <h1>ReAct Agent Demo</h1>
    <ApiKeyConfig />

    <el-card class="input-card">
      <el-input
        v-model="message"
        type="textarea"
        :rows="3"
        placeholder="请输入问题，例如：东京今天天气怎么样？"
      />
      <el-button type="primary" @click="sendMessage" :disabled="loading">
        {{ loading ? '处理中...' : '发送' }}
      </el-button>
    </el-card>

    <ReactTrace v-if="trace.length > 0" :trace="trace" />

    <el-card v-if="answer">
      <h3>最终回答</h3>
      <p>{{ answer }}</p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import ApiKeyConfig from './components/ApiKeyConfig.vue'
import ReactTrace from './components/ReactTrace.vue'
import { chat } from './api/agent'

const message = ref('')
const answer = ref('')
const trace = ref<any[]>([])
const loading = ref(false)

async function sendMessage() {
  if (!message.value.trim()) return
  loading.value = true
  try {
    const response = await chat({
      session_id: 'demo-session',
      message: message.value,
    })
    answer.value = response.data.answer
    trace.value = response.data.trace
  } catch (error) {
    answer.value = '请求失败: ' + (error as Error).message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}
.input-card {
  margin: 20px 0;
}
</style>