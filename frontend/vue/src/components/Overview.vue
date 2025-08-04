<template>
  <div class="overview">
    <!-- 系统状态提示 -->
    <el-alert
      title="🚀 航天风险管理系统"
      type="success"
      :closable="false"
      style="margin-bottom: 20px;"
    >
      <template #default>
        <p><strong>专业的航天质量风险管理智能平台</strong></p>
        <p>✅ 当前时间: {{ currentTime }}</p>
        <p>✅ API状态: {{ apiStatus }}</p>
        <p>✅ 系统状态: 正常运行</p>
      </template>
    </el-alert>

    <!-- 快速操作按钮区域 -->
    <el-card style="margin-bottom: 20px;">
      <template #header>
        <div style="display: flex; align-items: center;">
          <span style="font-size: 18px; font-weight: bold;">🎯 快速操作</span>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :span="4">
          <el-button
            type="primary"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/identification')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">🔍</div>
              <div>风险识别</div>
            </div>
          </el-button>
        </el-col>

        <el-col :span="4">
          <el-button
            type="success"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/assessment')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">⚖️</div>
              <div>风险评估</div>
            </div>
          </el-button>
        </el-col>

        <el-col :span="4">
          <el-button
            type="warning"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/response')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">🛡️</div>
              <div>风险应对</div>
            </div>
          </el-button>
        </el-col>

        <el-col :span="4">
          <el-button
            type="info"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/import')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">📁</div>
              <div>文件导入</div>
            </div>
          </el-button>
        </el-col>

        <el-col :span="4">
          <el-button
            type="primary"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/reports')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">📋</div>
              <div>报告生成</div>
            </div>
          </el-button>
        </el-col>

        <el-col :span="4">
          <el-button
            type="danger"
            size="large"
            style="width: 100%; height: 80px;"
            @click="$router.push('/visualization')"
          >
            <div style="text-align: center;">
              <div style="font-size: 24px;margin-bottom: 8px;">📈</div>
              <div>可视化分析</div>
            </div>
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-row :gutter="20">
      <!-- 左侧内容 -->
      <el-col :span="18">
        <!-- 关键指标 -->
        <el-row :gutter="20" style="margin-bottom: 20px;">
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric">
                <div class="metric-value">{{ stats.totalRisks }}</div>
                <div class="metric-label">总风险项目</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card high-risk">
              <div class="metric">
                <div class="metric-value">{{ stats.highRisks }}</div>
                <div class="metric-label">高风险项目</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric">
                <div class="metric-value">{{ stats.categories }}</div>
                <div class="metric-label">风险类别</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric">
                <div class="metric-value">{{ stats.assessments }}</div>
                <div class="metric-label">已评估项目</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 风险分布图表 -->
        <el-card style="margin-bottom: 20px;">
          <template #header>
            <span>风险等级分布</span>
          </template>
          <div ref="riskChart" style="height: 300px;"></div>
        </el-card>

        <!-- 类别分布 -->
        <el-card>
          <template #header>
            <span>风险类别分布</span>
          </template>
          <div ref="categoryChart" style="height: 300px;"></div>
        </el-card>
      </el-col>

      <!-- 右侧系统信息 -->
      <el-col :span="6">
        <el-card class="system-info-card">
          <template #header>
            <div style="text-align: center;">
              <h3 style="margin: 0;">系统信息</h3>
            </div>
          </template>

          <div class="system-info">
            <div class="info-item">
              <span class="info-label">系统状态:</span>
              <el-tag :type="systemStatus.type" size="large">
                {{ systemStatus.text }}
              </el-tag>
            </div>

            <div class="info-item">
              <span class="info-label">运行时间:</span>
              <span class="info-value">{{ uptime }}</span>
            </div>

            <div class="info-item">
              <span class="info-label">数据更新:</span>
              <span class="info-value">{{ lastUpdate }}</span>
            </div>

            <div class="quick-actions" style="margin-top: 20px;">
              <el-button type="primary" @click="refreshData" :loading="loading" style="width: 100%; margin-bottom: 10px; height: 40px;">
                🔄 刷新数据
              </el-button>

              <el-button type="success" @click="$router.push('/import')" style="width: 100%; height: 40px;display: flex; justify-content: center;">
                📁 导入文件
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { ref, reactive, onMounted, nextTick } from 'vue'
import api from '../utils/api'

export default {
  name: 'Overview',
  setup() {
    const loading = ref(false)
    const stats = reactive({
      totalRisks: 708,
      highRisks: 156,
      categories: 6,
      assessments: 542
    })

    const systemStatus = reactive({
      type: 'success',
      text: '系统正常运行'
    })

    // 测试数据
    const currentTime = ref(new Date().toLocaleString())
    const apiStatus = ref('连接正常')
    const uptime = ref('2小时30分钟')
    const lastUpdate = ref(new Date().toLocaleString())

    // 更新时间
    setInterval(() => {
      currentTime.value = new Date().toLocaleString()
      lastUpdate.value = new Date().toLocaleString()
    }, 1000)

    const riskChart = ref(null)
    const categoryChart = ref(null)

    const loadData = async () => {
      loading.value = true
      try {
        const response = await api.get('/overview')
        const data = response.data
        
        stats.totalRisks = data.total_risks || 0
        stats.highRisks = data.high_risks || 0
        stats.categories = data.categories || 0
        stats.assessments = data.assessments || 0
        
        await nextTick()
        initCharts(data)
      } catch (error) {
        console.error('加载数据失败:', error)
        stats.totalRisks = 0
        stats.highRisks = 0
        stats.categories = 0
        stats.assessments = 0
        
        await nextTick()
        initCharts()
      } finally {
        loading.value = false
      }
    }

    const initCharts = (data = null) => {
      // 风险等级分布图
      if (riskChart.value) {
        const chart1 = echarts.init(riskChart.value)
        chart1.setOption({
          title: { text: '风险等级分布', left: 'center' },
          tooltip: { trigger: 'item' },
          series: [{
            type: 'pie',
            radius: '60%',
            data: data?.risk_distribution || [
              { value: 0, name: '低风险', itemStyle: { color: '#67C23A' } },
              { value: 0, name: '中风险', itemStyle: { color: '#E6A23C' } },
              { value: 0, name: '高风险', itemStyle: { color: '#F56C6C' } },
              { value: 0, name: '极高风险', itemStyle: { color: '#909399' } }
            ]
          }]
        })
      }

      // 类别分布图
      if (categoryChart.value) {
        const chart2 = echarts.init(categoryChart.value)
        chart2.setOption({
          title: { text: '风险类别分布', left: 'center' },
          tooltip: { trigger: 'axis' },
          xAxis: {
            type: 'category',
            data: ['推进系统', '控制系统', '结构系统', '电力系统', '热控系统', '其他']
          },
          yAxis: { type: 'value' },
          series: [{
            type: 'bar',
            data: data?.category_counts || [0, 0, 0, 0, 0, 0],
            itemStyle: { color: '#409EFF' }
          }]
        })
      }
    }

    const refreshData = () => {
      loadData()
    }

    onMounted(() => {
      loadData()
    })

    return {
      loading,
      stats,
      systemStatus,
      riskChart,
      categoryChart,
      refreshData,
      currentTime,
      apiStatus,
      uptime,
      lastUpdate
    }
  }
}
</script>

<style scoped>
.overview {
  padding: 0;
}

.metric-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.metric-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.metric-card.high-risk {
  border-left: 4px solid #F56C6C;
}

.metric {
  padding: 10px;
}

.metric-value {
  font-size: 2.5em;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 5px;
}

.metric-label {
  color: #606266;
  font-size: 14px;
}

.rocket-card {
  height: 100%;
}

.rocket-container {
  text-align: center;
  padding: 20px;
}

.rocket-image {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  margin-bottom: 15px;
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.system-status {
  margin: 15px 0;
}

.quick-actions .el-button {
  width: 100%;
  margin-bottom: 10px;
  margin-left: 0;
}

.system-info-card {
  height: 100%;
}

.system-info {
  padding: 10px 0;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-label {
  font-weight: bold;
  color: #666;
}

.info-value {
  color: #333;
}
</style>
