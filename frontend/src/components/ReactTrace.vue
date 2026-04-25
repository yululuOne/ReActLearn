<template>
  <el-card>
    <h3>ReAct 推理轨迹</h3>

    <el-timeline>
      <el-timeline-item
        v-for="item in trace"
        :key="item.step"
        :timestamp="'Step ' + item.step"
        placement="top"
      >
        <div>
          <p><strong>Thought：</strong>{{ item.thought }}</p>

          <template v-if="item.action">
            <p><strong>Action：</strong>{{ item.action }}</p>
            <pre>{{ JSON.stringify(item.action_input, null, 2) }}</pre>
            <p><strong>Observation：</strong>{{ item.observation }}</p>
          </template>

          <template v-if="item.final_answer">
            <p><strong>Final Answer：</strong>{{ item.final_answer }}</p>
          </template>
        </div>
      </el-timeline-item>
    </el-timeline>
  </el-card>
</template>

<script setup lang="ts">
defineProps<{
  trace: any[]
}>()
</script>

<style scoped>
pre {
  background: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>