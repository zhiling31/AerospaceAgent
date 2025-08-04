<template>
  <div class="risk-response">
    <el-card class="input-card">
      <template #header>
        <span>🛡️ 风险应对建议</span>
      </template>
      
      <p style="margin-bottom: 16px; color: #666;">
        输入风险描述，系统将基于历史案例和专家知识库为您提供针对性的应对建议。
      </p>
      
      <el-input
        v-model="riskDescription"
        type="textarea"
        :rows="6"
        placeholder="请详细描述风险情况，包括风险类型、可能影响、发生概率等..."
        style="margin-bottom: 16px;"
      />
      
      <el-button
        type="primary"
        @click="handleGetRecommendations"
        :loading="loading"
        :disabled="!riskDescription.trim()"
        size="large"
      >
        🛡️ 获取应对建议
      </el-button>
    </el-card>

    <el-card v-if="recommendations.length > 0" class="result-card">
      <template #header>
        <span>💡 应对建议</span>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="(item, index) in recommendations"
          :key="index"
          :timestamp="`建议 ${index + 1}`"
        >
          {{ item }}
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import api from '../utils/api'
import { ElMessage } from 'element-plus' 
export default {
  name: 'RiskResponse',
  setup() {
    const loading = ref(false)
    const riskDescription = ref('')
    const recommendations = ref([])

    const handleGetRecommendations = async () => {
      if (!riskDescription.value.trim()) return

      loading.value = true
      try {
        const payload = { text: riskDescription.value }
        const response = await api.post('/response', payload, {
          headers: { 'Content-Type': 'application/json' }
        })

        recommendations.value = response.data.recommendations || []
      } catch (error) {
        console.error('获取风险应对建议失败:', error)
        const errorMsg = error.response?.data?.detail || error.message || '请求失败'
        ElMessage.error(`获取风险应对建议失败: ${errorMsg}`)
      } finally {
        loading.value = false
      }
    }

    return {
      loading,
      riskDescription,
      recommendations,
      handleGetRecommendations
    }
  }
}
</script>

<style scoped>
.risk-response {
  padding: 0;
}

.input-card,
.result-card {
  margin-bottom: 20px;
}
</style>
