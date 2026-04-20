<template>
  <div>
    <h2 class="page-title">实验参数配置</h2>
    <p class="page-subtitle">配置三项实验的参数，修改后立即生效</p>

    <div v-if="loading" style="text-align: center; padding: 60px 0;">
      <el-icon class="is-loading" :size="32" color="#4f46e5"><Loading /></el-icon>
    </div>

    <template v-else>
      <!-- 全局参数 -->
      <div class="config-section" v-if="hasModule('global')">
        <h3 class="section-title">
          <el-icon color="#4f46e5"><Setting /></el-icon>
          全局参数
        </h3>
        <div class="config-grid">
          <div v-for="(conf, name) in getSimpleConfigs('global')" :key="conf.id" class="config-item">
            <div class="config-label">
              <span>{{ conf.description || name }}</span>
              <span class="config-key">{{ name }}</span>
            </div>
            <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
            <el-button type="primary" text size="small" @click="saveParam(conf)"
              :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
          </div>
        </div>
      </div>

      <!-- 实验1参数 -->
      <div class="config-section" v-if="hasModule('exp1')">
        <h3 class="section-title">
          <el-icon color="#4f46e5"><Setting /></el-icon>
          实验一：HL风险实验参数
        </h3>
        <div class="config-grid">
          <div v-for="(conf, name) in getSimpleConfigs('exp1')" :key="conf.id" class="config-item">
            <div class="config-label">
              <span>{{ conf.description || name }}</span>
              <span class="config-key">{{ name }}</span>
            </div>
            <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
            <el-button type="primary" text size="small" @click="saveParam(conf)"
              :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
          </div>
        </div>
      </div>

      <!-- 实验2参数 - 三域独立配置 -->
      <div class="config-section">
        <h3 class="section-title">
          <el-icon color="#7c3aed"><Setting /></el-icon>
          实验二：风险决策参数（三域独立配置）
        </h3>

        <!-- 收益域 -->
        <div class="domain-panel" v-if="hasModule('exp2_gain')">
          <h4 class="domain-title gain-title">收益域参数</h4>
          <p class="domain-desc">方案A=100%获得X元；方案B=P%获得Y元，(100-P)%获得Z元</p>
          <div class="config-grid">
            <div v-for="(conf, name) in getSimpleConfigs('exp2_gain')" :key="conf.id" class="config-item">
              <div class="config-label">
                <span>{{ conf.description || name }}</span>
                <span class="config-key">{{ name }}</span>
              </div>
              <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
              <el-button type="primary" text size="small" @click="saveParam(conf)"
                :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
            </div>
          </div>
        </div>

        <!-- 损失域 -->
        <div class="domain-panel" v-if="hasModule('exp2_loss')">
          <h4 class="domain-title loss-title">损失域参数</h4>
          <p class="domain-desc">方案A=100%损失X元；方案B=P%损失Y元，(100-P)%损失Z元</p>
          <div class="config-grid">
            <div v-for="(conf, name) in getSimpleConfigs('exp2_loss')" :key="conf.id" class="config-item">
              <div class="config-label">
                <span>{{ conf.description || name }}</span>
                <span class="config-key">{{ name }}</span>
              </div>
              <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
              <el-button type="primary" text size="small" @click="saveParam(conf)"
                :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
            </div>
          </div>
        </div>

        <!-- 混合域 -->
        <div class="domain-panel" v-if="hasModule('exp2_mixed')">
          <h4 class="domain-title mixed-title">混合域参数</h4>
          <p class="domain-desc">方案A=100%获得X元；方案B=P%获得Y元，(100-P)%损失Z元</p>
          <div class="config-grid">
            <div v-for="(conf, name) in getSimpleConfigs('exp2_mixed')" :key="conf.id" class="config-item">
              <div class="config-label">
                <span>{{ conf.description || name }}</span>
                <span class="config-key">{{ name }}</span>
              </div>
              <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
              <el-button type="primary" text size="small" @click="saveParam(conf)"
                :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 实验3全局参数 -->
      <div class="config-section" v-if="hasModule('exp3')">
        <h3 class="section-title">
          <el-icon color="#2563eb"><Setting /></el-icon>
          实验三：数据交易参数（全局）
        </h3>
        <div class="config-grid">
          <div v-for="(conf, name) in getSimpleConfigs('exp3')" :key="conf.id" class="config-item">
            <div class="config-label">
              <span>{{ conf.description || name }}</span>
              <span class="config-key">{{ name }}</span>
            </div>
            <el-input v-model="conf.editValue" size="small" style="width: 160px;" />
            <el-button type="primary" text size="small" @click="saveParam(conf)"
              :loading="conf.saving" :disabled="conf.editValue === conf.value">保存</el-button>
          </div>
        </div>
      </div>

      <!-- 实验3按轮次参数 -->
      <div class="config-section" v-if="roundConfigs.length > 0">
        <h3 class="section-title">
          <el-icon color="#2563eb"><Setting /></el-icon>
          实验三：按轮次参数配置
        </h3>
        <p style="font-size: 13px; color: #64748b; margin-bottom: 16px;">
          配置每轮的业务价值（万元/万次）和价值等级。修改后点击"保存轮次配置"。
        </p>
        <el-table :data="roundConfigs" stripe style="margin-bottom: 16px;">
          <el-table-column prop="roundId" label="轮次" width="80" />
          <el-table-column label="价值等级" width="160">
            <template #default="{ row }">
              <el-select v-model="row.valueLevel" size="small" style="width: 120px;">
                <el-option label="低价值" value="low" />
                <el-option label="中价值" value="medium" />
                <el-option label="高价值" value="high" />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="业务价值（万元/万次）" width="220">
            <template #default="{ row }">
              <el-input-number v-model="row.businessValue" :precision="2" :step="0.1" :min="0" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="标签">
            <template #default="{ row }">
              <el-input v-model="row.label" size="small" style="width: 140px;" />
            </template>
          </el-table-column>
        </el-table>
        <el-button type="primary" :loading="roundSaving" @click="saveRoundConfigs">
          保存轮次配置
        </el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const loading = ref(true)
const roundSaving = ref(false)

const configs = ref({})
const roundConfigs = ref([])
let roundConfigParamId = null

function hasModule(mod) {
  return configs.value[mod] && Object.keys(configs.value[mod]).length > 0
}

function getSimpleConfigs(module) {
  const moduleConf = configs.value[module]
  if (!moduleConf) return {}
  const result = {}
  for (const [name, conf] of Object.entries(moduleConf)) {
    if (name === 'questions' || name === 'round_configs') continue
    result[name] = conf
  }
  return result
}

async function loadConfigs() {
  loading.value = true
  try {
    const res = await api.get('/admin/configs')
    if (res.success) {
      const raw = res.configs
      for (const module of Object.keys(raw)) {
        for (const name of Object.keys(raw[module])) {
          raw[module][name].editValue = raw[module][name].value
          raw[module][name].saving = false
        }
      }
      console.log('RAW CONFIG MODULES:', Object.keys(raw))
      console.log('RAW has exp2_gain:', !!raw.exp2_gain, Object.keys(raw.exp2_gain || {}))
      configs.value = raw
      console.log('CONFIGS VALUE MODULES:', Object.keys(configs.value))

      // 解析轮次配置
      if (raw.exp3_rounds?.round_configs) {
        roundConfigParamId = raw.exp3_rounds.round_configs.id
        try {
          roundConfigs.value = JSON.parse(raw.exp3_rounds.round_configs.value)
        } catch {
          roundConfigs.value = []
        }
      }
    }
  } catch (err) {
    ElMessage.error('加载配置失败')
  } finally {
    loading.value = false
  }
}

async function saveParam(conf) {
  conf.saving = true
  try {
    const res = await api.put(`/admin/configs/${conf.id}`, { value: conf.editValue })
    if (res.success) {
      conf.value = conf.editValue
      ElMessage.success('已保存')
    }
  } catch {
    ElMessage.error('保存失败')
  } finally {
    conf.saving = false
  }
}

async function saveRoundConfigs() {
  if (!roundConfigParamId) {
    ElMessage.error('轮次配置参数未找到')
    return
  }
  roundSaving.value = true
  try {
    const res = await api.put(`/admin/configs/${roundConfigParamId}`, {
      value: JSON.stringify(roundConfigs.value)
    })
    if (res.success) {
      ElMessage.success('轮次配置已保存')
    }
  } catch {
    ElMessage.error('保存失败')
  } finally {
    roundSaving.value = false
  }
}

onMounted(loadConfigs)
</script>

<style scoped>
.config-section {
  background: white; border-radius: var(--radius); border: 1px solid var(--border-color);
  padding: 24px; margin-bottom: 20px; box-shadow: var(--shadow-sm);
}
.section-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 16px; font-weight: 600; color: #1e293b; margin-bottom: 20px;
}
.config-grid { display: flex; flex-direction: column; gap: 12px; }
.config-item {
  display: flex; align-items: center; gap: 16px;
  padding: 10px 16px; background: #f8fafc; border-radius: 8px;
}
.config-label { flex: 1; }
.config-label span:first-child { font-size: 14px; color: #334155; font-weight: 500; }
.config-key { display: block; font-size: 11px; color: #94a3b8; font-family: monospace; }

/* 三域面板样式 */
.domain-panel {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
  background: #fafbfc;
}
.domain-title {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 4px;
  padding-left: 12px;
  border-left: 3px solid;
}
.gain-title { color: #16a34a; border-color: #16a34a; }
.loss-title { color: #dc2626; border-color: #dc2626; }
.mixed-title { color: #d97706; border-color: #d97706; }
.domain-desc {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 16px;
  padding-left: 15px;
}
</style>
