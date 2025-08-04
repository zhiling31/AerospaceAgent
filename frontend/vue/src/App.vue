<template>
  <div id="app">
    <el-container style="height: 100vh">
      <!-- 侧边栏 -->
      <el-aside width="250px" style="background-color: #304156">
        <div class="logo-container">
          <h3 style="color: white; margin: 20px 0; text-align: center;">航天风险管理系统</h3>
        </div>

        <el-menu
          :default-active="$route.path"
          router
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
        >
          <el-menu-item index="/overview">
            <span>📊 系统概览</span>
          </el-menu-item>

          <el-menu-item index="/identification">
            <span>🔍 风险识别</span>
          </el-menu-item>

          <el-menu-item index="/assessment">
            <span>⚖️ 风险评估</span>
          </el-menu-item>

          <el-menu-item index="/response">
            <span>🛡️ 风险应对</span>
          </el-menu-item>

          <el-menu-item index="/import">
            <span>📁 文件导入</span>
          </el-menu-item>

          <el-menu-item index="/reports">
            <span>📋 报告生成</span>
          </el-menu-item>

          <el-menu-item index="/visualization">
            <span>📈 可视化分析</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-container>
        <el-header style="background-color: #fff; padding: 0 20px; border-bottom: 1px solid #e6e6e6;">
          <div style="display: flex; align-items: center; height: 100%;">
            <h2 style="margin: 0; color: #303133;">{{ getPageTitle() }}</h2>
          </div>
        </el-header>
        
        <el-main style="padding: 20px; background-color: #f5f5f5; position: relative;">
          <!-- 右侧放大的火箭图片 -->
          <!-- <div style="position: fixed; top: 80px; right: 30px; z-index: 1000;">
            <img
              src="http://localhost:8001/static/Rocket.png"
              alt="航天风险管理系统"
              style="width: 200px; height: 200px; opacity: 0.8; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);"
            />
          </div> -->

          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
export default {
  name: 'App',
  methods: {
    getPageTitle() {
      const titles = {
        '/overview': '系统概览',
        '/identification': '风险识别',
        '/assessment': '风险评估',
        '/response': '风险应对',
        '/import': '文件导入',
        '/reports': '报告生成',
        '/visualization': '可视化分析'
      }
      return titles[this.$route.path] || '航天风险管理系统'
    }
  }
}
</script>

<style>
#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

.logo-container {
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #434a50;
}

.logo {
  width: 60px;
  height: 60px;
  border-radius: 50%;
}

.el-menu {
  border-right: none;
}

.el-menu-item {
  height: 50px;
  line-height: 50px;
}

.el-menu-item:hover {
  background-color: #434a50 !important;
}
</style>
