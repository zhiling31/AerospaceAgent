<template>
  <div class="risk-assessment">
    <el-card class="risks-card">
      <template #header>
        <span>📋 风险项目清单</span>
      </template>
      
      <el-table
        :data="risks"
        style="width: 100%"
        size="small"
      >
        <el-table-column prop="title" label="风险项目" show-overflow-tooltip />
        <el-table-column prop="category" label="类别" width="120" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="text" @click="selectRisk(row)">选择</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card v-if="selectedRisk" class="assessment-card">
      <template #header>
        <span>🔧 MCP工具风险评估</span>
      </template>
      
      <el-alert
        :title="`已选择风险项目：${selectedRisk.title}`"
        type="info"
        style="margin-bottom: 16px;"
      />
      
      <el-form :model="assessmentParams" label-width="120px">
        <el-form-item label="评估方法：">
          <el-select v-model="assessmentParams.method" style="width: 200px;">
            <el-option label="定量风险评估" value="定量风险评估" />
            <el-option label="定性风险评估" value="定性风险评估" />
            <el-option label="半定量风险评估" value="半定量风险评估" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="分析深度：">
          <el-select v-model="assessmentParams.depth" style="width: 200px;">
            <el-option label="基础分析" value="基础分析" />
            <el-option label="详细分析" value="详细分析" />
            <el-option label="深度分析" value="深度分析" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="分析选项：">
          <el-checkbox v-model="assessmentParams.include_uncertainty">
            包含不确定性分析
          </el-checkbox>
          <br />
          <el-checkbox v-model="assessmentParams.include_sensitivity">
            包含敏感性分析
          </el-checkbox>
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            @click="handleAssessment"
            :loading="loading"
            size="large"
          >
            ⚖️ 开始评估
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="assessmentResult" class="result-card">
      <template #header>
        <span>📊 评估结果</span>
      </template>
      
      <div class="result-content">
        <pre>{{ JSON.stringify(assessmentResult, null, 2) }}</pre>
      </div>
    </el-card>

    <el-card v-if="loading" class="loading-card">
      <div class="loading-content">
        <el-icon class="is-loading" size="large"><Loading /></el-icon>
        <div style="margin-top: 16px;">正在进行MCP风险评估...</div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import api from '../utils/api'
import { Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
export default {
  name: 'RiskAssessment',
  components: {  // 添加components选项
    Loading
  },
  setup() {
    const loading = ref(false)
    const risks = ref([])
    const selectedRisk = ref(null)
    const assessmentParams = reactive({
      method: '定量风险评估',
      depth: '基础分析',
      include_uncertainty: true,
      include_sensitivity: false
    })
    const assessmentResult = ref(null)

    const loadRisks = async () => {
      try {
        const response = await api.get('/risks?limit=50')
        risks.value = response.data.risks || []
      } catch (error) {
        console.error('加载风险列表失败:', error)
      }
    }

    const selectRisk = (risk) => {
      selectedRisk.value = risk
      assessmentResult.value = null
    }

    const handleAssessment = async () => {
      if (!selectedRisk.value) return

      loading.value = true
      assessmentResult.value = null
      try {
        const params = {
          risk_item: selectedRisk.value,
          ...assessmentParams
        }
        
        const response = await api.post('/assess', params)
        assessmentResult.value = response.data.assessment_result
      } catch (error) {
        console.error('风险评估失败:', error)
        const errorMsg = error.response?.data?.message || error.message || '请求失败'
        ElMessage.error(`风险评估失败: ${errorMsg}`)
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      loadRisks()
    })

    return {
      loading,
      risks,
      selectedRisk,
      assessmentParams,
      assessmentResult,
      selectRisk,
      handleAssessment
    }
  }
}
</script>

<style scoped>
.risk-assessment {
  padding: 0;
}

.risks-card,
.assessment-card,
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
