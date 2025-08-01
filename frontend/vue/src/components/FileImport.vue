<template>
  <div class="file-import">
    <el-card class="upload-card">
      <template #header>
        <span>📁 文件导入</span>
      </template>
      
      <p style="margin-bottom: 16px; color: #666;">
        支持导入Markdown (.md) 和文本 (.txt) 格式的风险数据文件。
        系统将自动解析文件内容并进行向量化处理。
      </p>
      
      <el-upload
        class="upload-dragger"
        drag
        :before-upload="handleUpload"
        :show-file-list="false"
        accept=".md,.txt"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 .md/.txt 文件，单个文件大小不超过 10MB
          </div>
        </template>
      </el-upload>

      <el-progress
        v-if="uploading"
        :percentage="50"
        status="active"
        style="margin-top: 16px;"
      />
      
      <div v-if="uploading" style="text-align: center; margin-top: 8px;">
        正在上传和处理文件...
      </div>
    </el-card>

    <el-card v-if="uploadResult" class="result-card">
      <template #header>
        <span>📊 导入结果</span>
      </template>
      
      <el-alert
        v-if="uploadResult.status === 'success'"
        title="文件导入成功"
        type="success"
        :closable="false"
      >
        <template #default>
          <p>文件名：{{ uploadResult.filename }}</p>
          <p>导入数据项：{{ uploadResult.imported_count }} 个</p>
          <p>数据已自动进行向量化处理并添加到知识库中。</p>
        </template>
      </el-alert>
      
      <el-alert
        v-else
        title="文件导入失败"
        :description="uploadResult.message || '未知错误'"
        type="error"
        :closable="false"
      />
    </el-card>

    <el-card class="info-card">
      <template #header>
        <span>📋 导入说明</span>
      </template>
      
      <h4>支持的文件格式：</h4>
      <ul>
        <li><strong>Markdown文件 (.md)</strong>：支持标准Markdown格式的风险数据</li>
        <li><strong>文本文件 (.txt)</strong>：每行一个风险项目的纯文本格式</li>
      </ul>
      
      <h4>数据处理流程：</h4>
      <ol>
        <li>文件上传和内容解析</li>
        <li>数据清洗和格式化</li>
        <li>自动分类和标签化</li>
        <li>向量化处理和索引构建</li>
        <li>集成到现有知识库</li>
      </ol>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import api from '../utils/api'

export default {
  name: 'FileImport',
  setup() {
    const uploading = ref(false)
    const uploadResult = ref(null)

    const handleUpload = async (file) => {
      uploading.value = true
      uploadResult.value = null

      try {
        const formData = new FormData()
        formData.append('file', file)

        const response = await api.post('/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        })

        uploadResult.value = response.data
      } catch (error) {
        console.error('文件上传失败:', error)
        uploadResult.value = {
          status: 'error',
          message: '文件上传失败'
        }
      } finally {
        uploading.value = false
      }

      return false // 阻止自动上传
    }

    return {
      uploading,
      uploadResult,
      handleUpload
    }
  }
}
</script>

<style scoped>
.file-import {
  padding: 0;
}

.upload-card,
.result-card,
.info-card {
  margin-bottom: 20px;
}

.upload-dragger {
  width: 100%;
}

.info-card h4 {
  margin-top: 16px;
  margin-bottom: 8px;
  color: #303133;
}

.info-card ul,
.info-card ol {
  margin-bottom: 16px;
  padding-left: 20px;
}

.info-card li {
  margin-bottom: 4px;
}
</style>
