<template>
  <div class="risk-identification">
    <el-card class="input-card">
      <template #header>
        <span>🤖 智能风险识别助手</span>
      </template>
      
      <p style="margin-bottom: 16px; color: #666;">
        描述您的风险识别需求，系统将自动选择合适的分析方法：
      </p>
      
      <ul style="margin-bottom: 20px; color: #666;">
        <li><strong>FMEA分析</strong>：包含"失效"、"故障模式"等关键词</li>
        <li><strong>FTA分析</strong>：包含"故障树"、"顶事件"等关键词</li>
        <li><strong>关键组件识别</strong>：包含"关键组件"、"重要组件"等关键词</li>
      </ul>
      
      <el-input
        v-model="userInput"
        type="textarea"
        :rows="4"
        placeholder="例如：我想分析发动机系统的失效模式，或者分析控制系统的故障树，或者识别关键组件..."
        style="margin-bottom: 16px;"
      />
      
      <el-button
        type="primary"
        @click="handleAnalysis"
        :loading="loading"
        :disabled="!userInput.trim()"
        size="large"
      >
        🔍 开始分析
      </el-button>
    </el-card>

    <el-card v-if="result" class="result-card">
      <template #header>
        <span>📊 {{ result.analysis_type }}结果</span>
      </template>
      
      <el-alert
        :title="`分析类型：${result.analysis_type}`"
        :description="`用户输入：${result.user_input}`"
        type="info"
        style="margin-bottom: 16px;"
      />
      
      <el-divider>分析结果</el-divider>
      
      <div v-if="result.result" class="result-content">
        <pre>{{ JSON.stringify(result.result, null, 2) }}</pre>
      </div>
    </el-card>

    <el-card v-if="loading" class="loading-card">
      <div class="loading-content">
        <el-icon class="is-loading" size="large"><Loading /></el-icon>
        <div style="margin-top: 16px;">正在进行风险识别分析...</div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import api from '../utils/api'
import { Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
export default {
  name: 'RiskIdentification',
  components: {  // 添加components选项
    Loading
  },
  setup() {
    const loading = ref(false)
    const userInput = ref('')
    const result = ref(null)

    const handleAnalysis = async () => {
      if (!userInput.value.trim()) {
        return
      }

      loading.value = true
      result.value = null
      try {
        const payload = { text: userInput.value }
        const response = await api.post('/identify', payload, {
          headers: { 'Content-Type': 'application/json' }
        })

        result.value = response.data
      } catch (error) {
        console.error('风险识别失败:', error)
        const errorMsg = error.response?.data?.message || error.message || '请求失败'
        ElMessage.error(`风险识别失败: ${errorMsg}`)
      } finally {
        loading.value = false
      }
    }

    return {
      loading,
      userInput,
      result,
      handleAnalysis
    }
  }
}
</script>

<style scoped>
.risk-identification {
  padding: 0;
}

.input-card,
.result-card,
.loading-card {
  margin-bottom: 20px;
}

.result-content {
  background: #f5f5f5;
  padding: 16px;
  border-radius: 6px;
}

.result-content pre {
  white-space: pre-wrap;
  margin: 0;
  font-family: 'Courier New', monospace;
}

.loading-content {
  text-align: center;
  padding: 40px;
}
</style>
