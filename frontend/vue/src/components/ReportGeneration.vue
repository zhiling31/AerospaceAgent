<template>
  <div class="report-generation">
    <el-card class="config-card">
      <template #header>
        <span>📄 报告生成</span>
      </template>
      
      <p style="margin-bottom: 16px; color: #666;">
        根据风险评估结果和分析数据生成专业的风险管理报告。
      </p>
      
      <el-form :model="reportConfig" label-width="120px">
        <el-form-item label="报告类型：">
          <el-select v-model="reportConfig.reportType" style="width: 300px;">
            <el-option label="综合风险评估报告" value="comprehensive" />
            <el-option label="分类风险分析报告" value="category" />
            <el-option label="风险趋势分析报告" value="trend" />
            <el-option label="风险缓解措施报告" value="mitigation" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="时间范围：">
          <el-date-picker
            v-model="reportConfig.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 300px;"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            @click="handleGenerateReport"
            :loading="generating"
            size="large"
          >
            📋 生成报告
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
    <el-card class="report-card" v-if="reportContent">
      <template #header>
        <span>📑 生成报告内容</span>
      </template>
      
      <div class="report-content">
        <h3>{{ reportContent.title }}</h3>
        <p class="report-meta">
          <span>报告类型: {{ reportContent.reportType }}</span>
          <span v-if="reportContent.dateRange">
            | 时间范围: {{ formatDate(reportContent.dateRange[0]) }} 至 {{ formatDate(reportContent.dateRange[1]) }}
          </span>
        </p>
        
        <div v-for="(section, index) in reportContent.sections" :key="index" class="report-section">
          <h4>{{ section.title }}</h4>
          <p v-for="(item, i) in section.content" :key="i">{{ item }}</p>
        </div>
      </div>
    </el-card>
    

    <el-card v-if="generating" class="loading-card">
      <div class="loading-content">
        <el-icon class="is-loading" size="large"><Loading /></el-icon>
        <div style="margin-top: 16px;">正在生成报告...</div>
      </div>
    </el-card>
    <el-card class="info-card">
      <template #header>
        <span>📋 报告类型说明</span>
      </template>
      
      <div class="report-type">
        <h4>📊 综合风险评估报告</h4>
        <p>包含系统整体风险状况、关键风险项目、风险等级分布、趋势分析等全面内容。</p>
      </div>
      
      <div class="report-type">
        <h4>🏷️ 分类风险分析报告</h4>
        <p>按风险类别（推进系统、控制系统、结构系统等）进行详细分析和对比。</p>
      </div>
      
      <div class="report-type">
        <h4>📈 风险趋势分析报告</h4>
        <p>分析风险随时间的变化趋势，识别风险演化模式和预警信号。</p>
      </div>
      
      <div class="report-type">
        <h4>🛡️ 风险缓解措施报告</h4>
        <p>针对识别的风险提供具体的缓解措施建议和实施计划。</p>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import api from '../utils/api'
export default {
  name: 'ReportGeneration',
  components: {  // 添加components选项
    Loading
  },
  setup() {
    const generating = ref(false)
    const reportContent = ref(null) 
    const reportConfig = reactive({
      reportType: 'comprehensive',
      dateRange: null
    })
    const formatDate = (date) => {
      return new Date(date).toLocaleDateString()
    }

    const handleGenerateReport = async () => {
      generating.value = true
      reportContent.value = null
      try {
        // 转换日期格式
        const params = {
          reportType: reportConfig.reportType,
          ...(reportConfig.dateRange && {
            startDate: reportConfig.dateRange[0].toISOString(),
            endDate: reportConfig.dateRange[1].toISOString()
          })
        }
        // 调用后端API生成报告
        const response = await api.post('/reports', params, {
            timeout: 10000  // 设置10秒超时
        })
        
        reportContent.value = response.data
        ElMessage.success('报告生成完成！')
      } catch (error) {
        const errorMsg = axios.isAxiosError(error) && error.code === 'ECONNABORTED' 
          ? '请求超时，请重试' 
          : error.message
        ElMessage.error('报告生成失败: ' + errorMsg)
      } finally {
        generating.value = false
        // reportContent.value = null // 清空之前的结果
      }
    }

    return {
      generating,
      reportConfig,
      reportContent,
      formatDate,
      handleGenerateReport
    }
  }
}
</script>

<style scoped>
.report-generation {
  padding: 0;
}

.config-card,
.info-card {
  margin-bottom: 20px;
}

.report-type {
  margin-bottom: 16px;
}

.report-type h4 {
  margin-bottom: 8px;
  color: #303133;
}

.report-type p {
  margin: 0;
  color: #666;
  line-height: 1.5;
}

.report-card {
  margin-bottom: 20px;
}

.report-content {
  padding: 10px;
}

.report-meta {
  color: #666;
  margin-bottom: 20px;
}

.report-meta span {
  margin-right: 10px;
}

.report-section {
  margin-bottom: 20px;
}

.report-section h4 {
  color: #409EFF;
  margin-bottom: 10px;
}

.report-section p {
  margin: 5px 0;
  line-height: 1.6;
}

.result-card,
.loading-card {
  margin-bottom: 20px;
}

.report-content {
  background: #f5f5f5;
  padding: 16px;
  border-radius: 6px;
}

.report-content pre {
  white-space: pre-wrap;
  margin: 0;
  font-family: 'Courier New', monospace;
}

.loading-content {
  text-align: center;
  padding: 40px;
}
</style>
