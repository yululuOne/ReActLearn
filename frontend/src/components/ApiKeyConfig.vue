<template>
  <el-card>
    <h3>API Key 配置状态</h3>
    <el-tag :type="llmConfigured ? 'success' : 'warning'" style="margin-right: 10px">
      OpenAI: {{ llmConfigured ? '已配置' : '未配置' }}
    </el-tag>
    <el-tag :type="deepseekConfigured ? 'success' : 'warning'" style="margin-right: 10px">
      DeepSeek: {{ deepseekConfigured ? '已配置' : '未配置' }}
    </el-tag>
    <el-tag :type="weatherConfigured ? 'success' : 'warning'">
      Weather: {{ weatherConfigured ? '已配置' : '未配置' }}
    </el-tag>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getConfig } from '../api/agent'

const llmConfigured = ref(false)
const deepseekConfigured = ref(false)
const weatherConfigured = ref(false)

onMounted(async () => {
  try {
    const config = await getConfig()
    llmConfigured.value = config.llm_configured
    deepseekConfigured.value = config.deepseek_configured
    weatherConfigured.value = config.weather_configured
  } catch (e) {
    // ignore
  }
})
</script>