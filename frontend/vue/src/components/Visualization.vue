<template>
  <div class="visualization">
    <el-card class="control-card">
      <template #header>
        <span>📊 可视化分析</span>
      </template>
      
      <el-row :gutter="16">
        <el-col :span="8">
          <label>图表类型：</label>
          <el-select v-model="chartType" style="width: 100%;">
            <el-option label="饼图" value="pie">
              🥧 饼图
            </el-option>
            <el-option label="柱状图" value="bar">
              📊 柱状图
            </el-option>
            <el-option label="折线图" value="line">
              📈 折线图
            </el-option>
          </el-select>
        </el-col>
        
        <el-col :span="8">
          <label>数据维度：</label>
          <el-select v-model="dataType" style="width: 100%;">
            <el-option label="风险等级" value="risk_level" />
            <el-option label="风险类别" value="category" />
            <el-option label="时间趋势" value="trend" />
          </el-select>
        </el-col>
        
        <el-col :span="8">
          <el-button type="primary" style="width: 100%;">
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
            <strong>总风险项目：</strong> 708
          </div>
          <div class="stat-item">
            <strong>高风险项目：</strong> 156
          </div>
          <div class="stat-item">
            <strong>风险类别：</strong> 6
          </div>
          <div class="stat-item">
            <strong>已评估项目：</strong> 542
          </div>
        </el-card>
        
        <el-card class="description-card">
          <template #header>
            <span>图表说明</span>
          </template>
          
          <div class="description-content">
            <p v-if="chartType === 'pie'">
              饼图显示不同风险等级的分布比例，帮助快速了解整体风险状况。
            </p>
            <p v-if="chartType === 'bar'">
              柱状图展示各风险类别的数量对比，便于识别重点关注领域。
            </p>
            <p v-if="chartType === 'line'">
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

export default {
  name: 'Visualization',
  setup() {
    const chartType = ref('pie')
    const dataType = ref('risk_level')
    const chartContainer = ref(null)
    let chartInstance = null

    const getPieOption = () => ({
      title: { text: '风险等级分布', left: 'center' },
      tooltip: { trigger: 'item' },
      legend: { orient: 'vertical', left: 'left' },
      series: [{
        type: 'pie',
        radius: '50%',
        data: [
          { value: 89, name: '低风险', itemStyle: { color: '#52c41a' } },
          { value: 234, name: '中风险', itemStyle: { color: '#faad14' } },
          { value: 229, name: '高风险', itemStyle: { color: '#ff4d4f' } },
          { value: 156, name: '极高风险', itemStyle: { color: '#8c8c8c' } }
        ],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }]
    })

    const getBarOption = () => ({
      title: { text: '风险类别分布', left: 'center' },
      tooltip: { trigger: 'axis' },
      xAxis: {
        type: 'category',
        data: ['推进系统', '控制系统', '结构系统', '电力系统', '热控系统', '其他']
      },
      yAxis: { type: 'value' },
      series: [{
        type: 'bar',
        data: [145, 132, 118, 98, 87, 128],
        itemStyle: { color: '#1890ff' },
        emphasis: {
          itemStyle: { color: '#40a9ff' }
        }
      }]
    })

    const getLineOption = () => ({
      title: { text: '风险趋势分析', left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['新增风险', '已缓解风险'] },
      xAxis: {
        type: 'category',
        data: ['1月', '2月', '3月', '4月', '5月', '6月']
      },
      yAxis: { type: 'value' },
      series: [
        {
          name: '新增风险',
          type: 'line',
          data: [12, 19, 15, 23, 18, 21],
          itemStyle: { color: '#ff4d4f' }
        },
        {
          name: '已缓解风险',
          type: 'line',
          data: [8, 14, 12, 18, 16, 19],
          itemStyle: { color: '#52c41a' }
        }
      ]
    })

    const getChartOption = () => {
      switch (chartType.value) {
        case 'pie':
          return getPieOption()
        case 'bar':
          return getBarOption()
        case 'line':
          return getLineOption()
        default:
          return getPieOption()
      }
    }

    const initChart = async () => {
      await nextTick()
      if (chartContainer.value) {
        if (chartInstance) {
          chartInstance.dispose()
        }
        chartInstance = echarts.init(chartContainer.value)
        chartInstance.setOption(getChartOption())
      }
    }

    watch([chartType, dataType], () => {
      initChart()
    })

    onMounted(() => {
      initChart()
    })

    return {
      chartType,
      dataType,
      chartContainer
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
  padding: 16px 0;
  font-size: 14px;
  line-height: 1.5;
  color: #666;
}
</style>
