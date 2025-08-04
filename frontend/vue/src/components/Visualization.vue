<template>
  <div class="visualization">
    <el-card class="control-card">
      <template #header>
        <span>📊 可视化分析</span>
      </template>
      
      <el-row :gutter="16" align="bottom">
        <el-col :span="12">
          <label style="margin-bottom: 12px; display: block;">数据维度：</label>
          <el-select v-model="dataType" style="width: 100%;">
            <el-option label="风险等级 - 饼图" value="risk_level">
              🥧 风险等级 - 饼图
            </el-option>
            <el-option label="风险类别 - 柱状图" value="category">
              📊 风险类别 - 柱状图
            </el-option>
            <el-option label="风险趋势 - 折线图" value="trend">
              📈 风险趋势 - 折线图
            </el-option>
          </el-select>
        </el-col>
        
        <el-col :span="12">
          <el-button 
            type="primary" 
            style="width: 100%;
            height: 33px;
            margin-top: 28px;"
            @click="handleRefresh"
            :loading="loading"
          >
            🔄 刷新数据
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="16">
        <el-card class="chart-card">
          <template #header>
            <span>主要图表</span>
          </template>
          
          <div ref="chartContainer" style="height: 400px;"></div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="stats-card">
          <template #header>
            <span>统计信息</span>
          </template>
          
          <div class="stat-item">
            <strong>总风险项目：</strong> {{ statsData.total || 0 }}
          </div>
          <div class="stat-item">
            <strong>高风险项目：</strong>  {{ statsData.highRisk || 0 }}
          </div>
          <div class="stat-item">
            <strong>风险类别：</strong> {{ statsData.categories || 0 }}
          </div>
          <div class="stat-item">
            <strong>已评估项目：</strong> {{ statsData.assessed || 0 }}
          </div>
        </el-card>
        
        <el-card class="description-card">
          <template #header>
            <span>图表说明</span>
          </template>
          
          <div class="description-content">
            <p v-if="getChartType() === 'pie'">
              饼图显示不同风险等级的分布比例，帮助快速了解整体风险状况。
            </p>
            <p v-if="getChartType() === 'bar'">
              柱状图展示各风险类别的数量对比，便于识别重点关注领域。
            </p>
            <p v-if="getChartType() === 'line'">
              折线图反映风险随时间的变化趋势，支持风险预测和预警。
            </p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import api from '../utils/api'

export default {
  name: 'Visualization',
  setup() {
    const dataType = ref('risk_level')
    const chartContainer = ref(null)
    let chartInstance = null
    const statsData = ref({})
    const loading = ref(false)

    const getChartType = () => {
      switch(dataType.value) {
        case 'risk_level': return 'pie'
        case 'category': return 'bar'
        case 'trend': return 'line'
        default: return 'pie'
      }
    }
    const fetchStatsData = async () => {
      try {
        const response = await api.get('/visualization/stats')
        statsData.value = response.data
      } catch (error) {
        console.error('获取统计信息失败:', error)
      }
    }

    // 获取图表数据
    const fetchChartData = async () => {
      try {
        const response = await api.post('/visualization/chart', {
          chartType: getChartType(),
          dataType: dataType.value
        })
        return response.data
      } catch (error) {
        console.error('获取图表数据失败:', error)
        return null
      }
    }
    const getPieOption = async () => {
      const data = await fetchChartData()
      return {
        title: { text: '风险等级分布', left: 'center' },
        tooltip: { trigger: 'item' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
          type: 'pie',
          radius: '50%',
          data: data?.pieData || [],
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
    }
    const getBarOption = async () => {
      const data = await fetchChartData()
      return {
        title: { text: '风险类别分布', left: 'center' },
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: data?.barData?.xAxis || ['推进系统', '控制系统', '结构系统', '电力系统', '热控系统', '其他']
        },
        yAxis: { type: 'value' },
        series: [{
          type: 'bar',
          data: data?.barData?.series || [],
          itemStyle: { color: '#1890ff' },
          emphasis: {
            itemStyle: { color: '#40a9ff' }
          }
        }]
      }
    }

    const getLineOption = async () => {
      const data = await fetchChartData()
      return {
        title: { 
          text: '风险趋势分析', 
          left: 'center',
          top: 0  // 标题位置微调
        },
        tooltip: { trigger: 'axis' },
        legend: { 
          data: ['新增风险', '已缓解风险'],
          top: 10,  // 图例距离顶部距离
          padding: [40, 0, 0, 0]  // 图例内边距
        },
        grid: {
          top: 80,  // 图表区域距离顶部距离
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: data?.lineData?.xAxis || ['1月', '2月', '3月', '4月', '5月', '6月']
        },
        yAxis: { type: 'value' },
        series: [
          {
            name: '新增风险',
            type: 'line',
            data: data?.lineData?.series?.[0]?.data || [],
            itemStyle: { color: '#ff4d4f' }
          },
          {
            name: '已缓解风险',
            type: 'line',
            data: data?.lineData?.series?.[1]?.data || [],
            itemStyle: { color: '#52c41a' }
          }
        ]
      }
    }
  

    const getChartOption = async () => {
      switch (getChartType()) {
        case 'pie':
          return await getPieOption()
        case 'bar':
          return await getBarOption()
        case 'line':
          return await getLineOption()
        default:
          return await getPieOption()
      }
    }
    const handleRefresh = async () => {
      await fetchStatsData()
      await initChart()
    }

    const initChart = async () => {
      loading.value = true
      try {
        await nextTick()
        if (chartContainer.value) {
          if (chartInstance) {
            chartInstance.dispose()
          }
          chartInstance = echarts.init(chartContainer.value)
          const option = await getChartOption()
          chartInstance.setOption(option)
        }
      } finally {
        loading.value = false
      }
    }

    watch([dataType], () => {
      initChart()
    })

    onMounted(() => {
      fetchStatsData()
      initChart()
    })

    return {
      dataType,
      chartContainer,
      statsData,
      loading,
      handleRefresh,
      getChartType
    }
  }
}
</script>

<style scoped>
.visualization {
  padding: 0;
}

.control-card,
.chart-card,
.stats-card,
.description-card {
  margin-bottom: 20px;
}

.stat-item {
  margin-bottom: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.stat-item:last-child {
  border-bottom: none;
}

.description-content {
  padding: 12px 0;
  font-size: 14px;
  line-height: 1.5;
  color: #666;
  text-align: left;
}

.description-content p {
  margin-bottom: 0px;  /* 添加段落间距 */
}
.description-content p:last-child {
  margin-bottom: 0;  /* 最后一个段落不加间距 */
}
</style>
